# Django Cotton

Wrap the package's field markup in your own Django Cotton components, and forward HTML attributes from the component call to the input. Cotton is an optional template composition layer. Keep the form renderer as the source of field markup; use Cotton for app-owned wrappers, slots, and layouts. Cotton is not installed or configured by this package.

For setup, follow [Cotton's quickstart](https://django-cotton.com/docs/quickstart). With Django's standard template configuration, Cotton is installed as `django_cotton`; keep `FORM_RENDERER` pointed at the package renderer:

```python
INSTALLED_APPS = [
    # ...
    "django.forms",
    "daisy_forms",
    "django_cotton",
]

FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
```

If the project has custom template loaders, follow Cotton's manual setup instructions and preserve the existing loader order. Cotton's `COTTON_DIR`, naming, and context-isolation settings belong to the host application.

## A field component

Declare component props with `<c-vars>`. The remaining `attrs` mapping is forwarded to the Django widget using `widget_attrs`; it is not printed on the wrapper.

```django
{# templates/cotton/ui/field.html #}
{% load daisy_forms %}
<c-vars field hide_label wrapper_class="" />

<div class="min-w-0 w-full {{ wrapper_class }}">
  {% if hide_label %}
    {% daisy_field field label_class="sr-only" widget_attrs=attrs %}
  {% else %}
    {% daisy_field field widget_attrs=attrs %}
  {% endif %}
</div>
```

Use the component where its app-specific layout is useful:

```django
<c-ui.field
  :field="form.email"
  wrapper_class="md:col-span-2"
  class="input-sm"
  hx-post="{% url 'validate_email' %}"
  hx-trigger="blur"
/>
```

The caller's `class`, `hx-*`, Alpine, `data-*`, and ordinary `aria-*` attributes reach the widget. The tag applies its attribute allowlist and Django's widget escaping. Names are compared and rendered lowercased, as the HTML parser does, so `Class` merges into `class` and `Label` counts as the `label` field option. `aria-describedby` and `aria-invalid` are reserved, and inline event handler attributes are rejected. Mapping values must be strings, numbers, or booleans, so Cotton's dynamic `:maxlength="10"` works; numbers render as strings, and `None` and `False` omit the attribute. `required` and `disabled` can't be `False`: Django sets them from `field.required`, `form.use_required_attribute`, and `field.disabled` after merging widget attributes, so change those instead. Alpine shorthand names (`@click`, `:class`) are rejected; use the long form, such as `x-bind:class`. `x-on`/`@` handlers stay disallowed like other inline event handlers.

!!! warning "Forwarded attributes can run JavaScript"

    Alpine evaluates expressions in `x-data`, `x-bind`, `x-model`, `x-effect`, `x-show`, and similar directives, and htmx evaluates `js:` values in `hx-vals` and filters in `hx-trigger`. The allowlist blocks inline handlers but does not inspect these values. Pass only template-author values through `widget_attrs`, never user input. See Alpine's [CSP build](https://alpinejs.dev/advanced/csp) and htmx's [security notes](https://htmx.org/docs/#security).

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="../assets/demo/widget-attrs-dark-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="../assets/demo/widget-attrs-dark-desktop.png">
  <source media="(max-width: 600px)" srcset="../assets/demo/widget-attrs-light-mobile.png">
  <img alt="The field component forwards HTMX and data attributes to its input, with the wrapper spanning two columns at desktop widths" src="../assets/demo/widget-attrs-light-desktop.png" width="880">
</picture>

The screenshots cover 390px and 1280px in light and dark color schemes. Regenerate them with `just demo-images` after editing the preview or component API.

## Attribute ownership

| Attribute or value                            | Destination              | Set it with                                                                    |
| --------------------------------------------- | ------------------------ | ------------------------------------------------------------------------------ |
| `class`                                       | Widget                   | Cotton call-site attribute or Django widget `attrs`                            |
| `wrapper_class`                               | Outer field group        | Cotton component prop                                                          |
| `hx-*`, `data-*`, Alpine and allowed `aria-*` | Widget                   | Cotton call-site attribute forwarded through `widget_attrs`, or widget `attrs` |
| `field`, `hide_label`, slots                  | Component only           | `<c-vars>` or Cotton slot markup                                               |
| `aria-describedby`, `aria-invalid`            | Reserved by this package | Help text and errors; the tag rejects overrides                                |

Django sets `aria-invalid` for fields with errors and adds `aria-describedby` for help text and errors when the caller doesn't supply one ([`BoundField.build_widget_attrs`](https://docs.djangoproject.com/en/6.1/ref/forms/api/#django.forms.BoundField.build_widget_attrs)). Django would keep a caller's `aria-describedby`; this package rejects it so the field's help and error IDs stay linked.

Keep `class` and `wrapper_class` distinct. Cotton's `class:merge` merges a component's own `class` default with the caller's `class`; use it only when the component contract assigns `class` to the wrapper. In the example above, `class` belongs to the widget, so wrapper layout uses `wrapper_class` instead.

Set stable, form-wide widget attributes on the Django field. Use the Cotton attribute bag for per-instance behavior. Don't emit the same attributes on both the wrapper and widget.

## HTMX and template fragments

The field component forwards widget-level HTMX attributes, while the view chooses the full page or fragment and response status. Keep the same field renderer in both paths. For Django 6.0 and newer, host projects may use Django's native [template partials](https://docs.djangoproject.com/en/6.1/ref/templates/language/#template-partials); package templates continue using Django's older include API to support Django 5.2.

See [HTMX form validation](../recipes/htmx-form-validation.md) for a complete response example. Cotton's [attribute](https://django-cotton.com/docs/attributes), [attribute proxying](https://django-cotton.com/docs/attribute-proxying), [component](https://django-cotton.com/docs/components), and [slot](https://django-cotton.com/docs/c-slot) documentation covers the component syntax.

If a forwarded attribute is rejected, see the `widget_attrs` entries in [Troubleshooting](troubleshooting.md#widget_attrs-is-rejected).

Next: [Layouts & addons](layouts-addons.md).
