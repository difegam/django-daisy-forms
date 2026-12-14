# How rendering works

django-daisy-forms does not run its own rendering pipeline. It plugs into the one Django already has: the form renderer, `BoundField`, and the template engine. This page follows one field from `{{ form }}` to HTML.

## The pieces

Setting `FORM_RENDERER` is the only switch. `DaisyFormRenderer` subclasses Django's `TemplatesSetting` and changes four class attributes:

```python
class DaisyFormRenderer(TemplatesSetting):
    form_template_name = "daisy_forms/form.html"
    formset_template_name = "daisy_forms/formset.html"
    field_template_name = "daisy_forms/field.html"
    bound_field_class = DaisyBoundField
```

`DaisyHorizontalFormRenderer` extends it and swaps only `field_template_name` to `daisy_forms/field_horizontal.html`.

## From `{{ form }}` to HTML

```mermaid
flowchart TD
    A["{{ form }}"] --> R["DaisyFormRenderer<br/>form_template_name"]
    R --> F["daisy_forms/form.html"]
    F -->|"form declares fieldsets"| FS["daisy_forms/fieldset.html"]
    FS --> FR["_fieldset_rows.html"]
    FR --> G["field.as_field_group()"]
    F -->|"no fieldsets"| G
    G --> B["DaisyBoundField<br/>bound_field_class"]
    B --> T["daisy_forms/field.html<br/>or field_horizontal.html"]
    T --> M["_field_meta.html<br/>help text and errors"]
    T --> W["{{ field }}"]
    W --> AW["DaisyBoundField.as_widget()"]
    AW --> BA["build_widget_attrs()<br/>adds daisyUI classes"]
    AW --> WT["Widget template<br/>stock or daisy_forms/widgets/*"]
```

1. `{{ form }}` asks the renderer for `form_template_name`, which is `daisy_forms/form.html`.
2. `form.html` renders non-field errors in an `alert`, then each field. If the form declares `fieldsets`, it renders them through `fieldset.html`. Otherwise it calls `field.as_field_group()` for every visible field. Hidden fields render last.
3. Django builds each bound field with the renderer's `bound_field_class`, so every field is a `DaisyBoundField`.
4. `as_field_group()` renders `field_template_name`: the label or legend, the help text and errors from `_field_meta.html`, and the widget.
5. `DaisyBoundField.as_widget()` copies the widget, adds classes, and renders it.

## What `DaisyBoundField` decides

The bound field holds the per-field choices. It never modifies the widget instance on your form. It works on a copy for each render.

| Decision                       | Source                                                                                                       |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| daisyUI component class        | Widget class lookup in `WIDGET_CLASSES`, then the effective `type` (for example `range`)                     |
| Error state                    | `input-error` and the other `-error` variants when `field.errors` is not empty                               |
| Width                          | `w-full` on sized components, dropped for text inputs with addons                                            |
| Field options                  | `label`, `label_class`, `wrapper_class`, `template`, `choices`, `prefix`, `suffix`                           |
| Extra attributes               | `class`, `hx-*`, `data-*` and similar                                                                        |
| Widget template                | Stock radio, checkbox group and file input templates are swapped for `daisy_forms/widgets/*`                 |

Field options and extra attributes come from two places. A form's `daisy_fields` mapping applies them when the bound field is created. The `{% daisy_field %}` tag copies the bound field, applies its arguments on top, and calls `as_field_group()` on the copy. See [Per-field control](../guide/per-field-control.md).

## Which widgets are touched

`DaisyBoundField` only styles widgets that it can map. For each widget it checks the template name:

- Stock Django widgets and subclasses that keep the parent's template get a daisyUI class.
- Widgets with their own template are rendered unchanged. They still sit inside the field wrapper, and `class` and other attributes pass through as widget attributes.
- `HiddenInput` gets no class.

Django's global widget templates are never overridden. The three daisy-specific widget templates (radio, checkbox group, clearable file input) are selected on the copy at render time. See [Custom widget passthrough](../recipes/custom-widget-passthrough.md).

## Where things go wrong

- `DaisyBoundField` is only used if the renderer is active. A form with its own `default_renderer`, or a field built with a plain `BoundField`, renders without daisyUI classes.
- `TemplatesSetting` renders form templates through your project's template engine. `"django.forms"` must be in `INSTALLED_APPS` so Django's own form templates are found next to the `daisy_forms/*` ones.
- The classes are only useful if Tailwind sees them. See [Tailwind CSS](../guide/tailwind-css.md).

Run `python manage.py check --tag templates` to catch the common setup mistakes. See [System checks](../reference/system-checks.md).

Next: [Rendering forms](../guide/rendering.md) lists the widget-to-class mapping and the markup each field produces.
