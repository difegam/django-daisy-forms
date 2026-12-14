# Troubleshooting

Find the symptom, read the cause, apply the fix. Start with the system checks, which catch the two most common setup mistakes:

```bash
python manage.py check --tag templates
```

The `daisy_forms` checks carry Django's `templates` tag. `--tag daisy_forms` is not a valid tag. See [System checks](../reference/system-checks.md).

## Fields render without daisyUI styling

**Symptom.** The HTML has classes such as `input` and `fieldset`, but the page shows unstyled controls.

**Cause.** Tailwind removed the classes because it never saw them. It does not scan `site-packages`, so it only knows the package classes through the file `daisy_forms_css` writes.

**Fix.** Check these in order:

1. Generate the file and commit it:

    ```bash
    python manage.py daisy_forms_css --output static/src/daisy-forms.css
    ```

2. Import it after Tailwind and daisyUI, then rebuild:

    ```css
    @import "tailwindcss";
    @plugin "daisyui";
    @import "./daisy-forms.css";
    ```

3. Probe the compiled CSS. `input-error` is a good marker because the package emits it and projects rarely write it:

    ```bash
    grep -c "\.input-error" static/css/main.css
    ```

    A count of zero means the generated file is not part of the build.

4. Confirm Tailwind 4.1 or later and daisyUI 5.0.36 or later.

5. After a package upgrade, regenerate. `daisy_forms_css --check` in CI catches stale files. See [Tailwind CSS integration](tailwind-css.md).

## Fields render as plain Django markup

**Symptom.** The output has no daisyUI classes and no `fieldset` wrapper.

**Cause.** The package renderer is not in use.

**Fix.**

- Set `FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"`. `daisy_forms.W001` warns when it is missing, points to another renderer, or cannot be imported.
- Add `"django.forms"` to `INSTALLED_APPS`. `daisy_forms.E001` reports it missing.
- Look for a form with its own `default_renderer`, or a field with `bound_field_class = BoundField`. Both override the global renderer. See [Opting out](per-field-control.md#opting-out-of-the-tag).

## TemplateDoesNotExist: daisy_forms/form.html

**Symptom.** Rendering a form raises `TemplateDoesNotExist` for a `daisy_forms/...` template.

**Cause.** `DaisyFormRenderer` extends Django's `TemplatesSetting`, which loads templates through your `TEMPLATES` setting. The package templates are found through app directories.

**Fix.** Keep `"daisy_forms"` in `INSTALLED_APPS` and `"APP_DIRS": True` on the `DjangoTemplates` backend, or add a loader that can find app templates.

## `{% daisy_field %}` raises "cannot be used on a field that opts out"

**Symptom.** `TemplateSyntaxError: {% daisy_field %} cannot be used on a field that opts out of DaisyBoundField ...`

**Cause.** The field is a plain Django `BoundField`. That happens when the renderer is not set (the previous section), or when the field sets `bound_field_class = BoundField`.

**Fix.** Set the renderer. To keep a field plain on purpose, render it with `{{ field }}` instead of the tag.

## A custom or third-party widget is unstyled

**Cause.** Only widgets in the registry get a daisyUI class. Widgets with their own templates are never changed.

**Fix.** Subclass a registered widget, or pass the class through the widget's `attrs`. See [Widgets](../reference/widgets.md#unregistered-widgets).

## Classes from `class+=` or `label_class` have no effect

**Cause.** Classes you write in your own templates reach the page only if Tailwind scans those templates. The generated package file does not cover your classes.

**Fix.** Include your template directories in Tailwind's sources, or list the classes with `@source inline()`. Write class names as complete literals so Tailwind can detect them.

## `{% daisy_field %}` errors

Errors raised at compile time appear when the template loads. Render-time errors appear when the field renders.

| Message                                                                             | When    | Cause and fix                                                                                                                                    |
| ----------------------------------------------------------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `Attribute is not allowed: onclick`                                                 | Compile | Inline handlers (`on*`, `hx-on*`, `x-on*`, `x-init`) and `aria-invalid`/`aria-describedby` are rejected. Use `hx-*` attributes or a script file. |
| `Only class supports +=`                                                            | Compile | `+=` works only with `class`. Use `=` for other attributes.                                                                                      |
| `Invalid daisy_field attribute: foo`                                                | Compile | Every argument after the field must be `name=value`. Alpine shorthands such as `@click` fail here too; use `x-bind:class`.                       |
| `daisy_field requires a bound field`                                                | Compile | The tag has no field argument.                                                                                                                   |
| `{% daisy_field %} expected a bound field, got ''.`                                 | Render  | The field name is misspelled or the form is missing from the template context.                                                                   |
| `choices must be set to 'inline'.`                                                  | Render  | `choices` accepts only `"inline"`.                                                                                                               |
| `choices='inline' requires a stock RadioSelect or CheckboxSelectMultiple widget.`   | Render  | Inline choices work only with those widgets and their stock templates.                                                                           |
| `prefix and suffix require a stock widget rendered with daisyUI's input component.` | Render  | Addons work only with stock single-line inputs. Not textarea, select, checkbox, radio, file, hidden, or custom templates.                        |

See the [template tag reference](../reference/template-tags.md) for the full API.

## `widget_attrs` is rejected

`widget_attrs` takes a mapping, usually a Cotton component's `attrs`. Each key follows the rules for named attributes. Errors are `TemplateSyntaxError` at render time:

| Message                                                                   | Cause and fix                                                                                                                            |
| ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `widget_attrs must resolve to a mapping.`                                 | The variable is missing or not a dict. Check the name passed to the tag.                                                                 |
| `Attribute is not allowed: <name>`                                        | The mapping contains an inline handler, a managed `aria-*` attribute, or an invalid name.                                                |
| `cannot set field option: label`                                          | Field options such as `label`, `wrapper_class`, and `template` cannot travel in the mapping. Pass them as tag arguments or Cotton props. |
| `required=False has no effect because Django sets it from the field; ...` | Django re-adds `required` and `disabled` from the field. Change `field.required` or `field.disabled`.                                    |
| `class must be a string.`                                                 | Pass `class` as text.                                                                                                                    |
| `widget_attrs values must be strings, numbers, or booleans: <name>`       | Lists, dicts, and objects are rejected. `None` values are skipped instead.                                                               |

`widget_attrs` is not allowed in a form's `daisy_fields`. There it raises `ImproperlyConfigured: Form.daisy_fields['email']: widget_attrs is only supported as a {% daisy_field %} argument; declare attributes as flat keys.` See [Django Cotton](cotton.md).

## `ImproperlyConfigured` from `daisy_fields` or `fieldsets`

These raise when a bound field is first accessed (for example by `{{ form }}`, `form["email"]`, or iterating the form), with the form class name in the message.

| Message                                                         | Fix                                         |
| --------------------------------------------------------------- | ------------------------------------------- |
| `Form.daisy_fields must be a mapping.`                          | Use `{field_name: {option: value}}`.        |
| `Form.daisy_fields names unknown fields: nope.`                 | Match the keys to field names on the form.  |
| `Form.daisy_fields['email'] must be a mapping.`                 | Each value must be a dict of options.       |
| `Form.daisy_fields['email']: Attribute is not allowed: onclick` | Same attribute rules as the tag.            |
| `Form.fieldsets entries must be (title, options) pairs.`        | Write `("Title", {"fields": (...)})`.       |
| `Form.fieldsets options must be a mapping with 'fields'.`       | Add the `"fields"` key.                     |
| `Form.fieldsets names an unknown field: 'nope'.`                | Fix the field name.                         |
| `Form.fieldsets lists 'email' more than once.`                  | List each field in one place only.          |
| `Form.fieldsets rows hold at most 4 fields.`                    | Split the tuple into rows of four or fewer. |

See [Per-field control](per-field-control.md#declaring-options-on-the-form) and [Layouts & addons](layouts-addons.md#fieldsets).

## Add and Remove buttons do nothing

**Symptom.** A dynamic or table formset renders, but the Add and Remove buttons are missing or inert.

**Cause.** The buttons start hidden and only the script reveals them. The script is not loaded, or its URL returns 404.

**Fix.**

1. Load it once on the page:

    ```django
    {% load static %}
    <script src="{% static 'daisy_forms/js/formset.js' %}" defer></script>
    ```

2. Keep `django.contrib.staticfiles` in `INSTALLED_APPS` so the file is found, and run `collectstatic` in production.

3. After inserting markup by other means than htmx, call `window.daisyForms.initFormsets(element)`.

Without the script the formset still submits like `{{ formset }}`, with a visible `DELETE` checkbox.

## Validation errors do not appear after an htmx request

**Symptom.** An htmx form posts, the server returns the re-rendered form with status `422`, and the page does not change.

**Cause.** htmx 2 does not swap `4xx` responses by default.

**Fix.** Keep returning `422` and tell htmx to swap it:

```html
<meta name="htmx-config" content='{"responseHandling":[
  {"code":"204","swap":false},
  {"code":"[23]..","swap":true},
  {"code":"422","swap":true},
  {"code":"[45]..","swap":false,"error":true},
  {"code":"...","swap":false}
]}' />
```

Also check that `hx-target` points at an element that survives the swap and that the fragment keeps the same `id`. See the [HTMX form validation recipe](../recipes/htmx-form-validation.md).

## A change to the package markup has no effect

**Cause.** A template in your project shadows the package one, or the browser serves cached CSS.

**Fix.** Look for `templates/daisy_forms/` in your project. Overrides must keep `aria-describedby`, `aria-invalid`, and the `{id}_helptext` and `{id}_error` ids; include `_field_meta.html` or render equivalent markup. See [Templates](../reference/templates.md#overriding-templates).

Still stuck? Open an issue with your `FORM_RENDERER`, `INSTALLED_APPS`, and the rendered HTML.

Next: [Reference](../reference/index.md).
