# Custom widget passthrough

## Problem

You use a widget that daisyUI has no component for, such as a third-party picker. You want the field label, help text, and errors to match the other fields, and you want to pass attributes to the widget.

## Code

A widget with its own template is rendered as written. `DaisyBoundField` does not add a class to it, but the field wrapper and the attributes still apply. This widget renders a custom element and includes Django's `attrs.html`:

```python
# widgets.py
from django import forms


class Picker(forms.Widget):
    template_name = "widgets/picker.html"
```

```django
{# templates/widgets/picker.html #}
<my-picker name="{{ widget.name }}"{% include "django/forms/widgets/attrs.html" %}></my-picker>
```

Pass attributes from the template with `widget_attrs`, a mapping from the view or a custom filter, or with flat attributes:

```django
{% load daisy_forms %}
{% daisy_field form.color widget_attrs=picker_attrs class+="picker-lg" %}
```

With `picker_attrs = {"data-palette": "brand"}` in the context.

## Result

The field gets the usual `fieldset`, label, and error markup. The widget keeps its own markup plus the merged attributes:

```html
<div class="fieldset">
<label class="fieldset-legend" for="id_color">Color<span class="text-error" aria-hidden="true"> *</span></label>

<my-picker name="color" data-palette="brand" class="picker-lg" required id="id_color"></my-picker>
</div>
```

## Variants

Subclass a registered widget to keep daisyUI styling. A subclass that keeps its parent's stock template gets the parent's class, and the effective `input_type` picks the component:

```python
class PhoneInput(forms.TextInput):
    input_type = "tel"
```

```html
<input type="tel" name="phone" placeholder="+1" required class="input w-full" id="id_phone">
```

## Edge cases

- `widget_attrs` values must be strings, numbers, or booleans. Inline handlers (`onclick`, `hx-on:*`, `x-on:*`, `x-init`) and `aria-invalid` and `aria-describedby` raise `TemplateSyntaxError`.
- `widget_attrs` is a tag argument only. In `daisy_fields`, write attributes as flat keys.
- Your widget template must render the attrs. Without `{% include "django/forms/widgets/attrs.html" %}`, they are dropped.
- Classes that you add with `class+=` are your own. Tailwind generates them only if it scans the template that contains them.

See [Widgets](../reference/widgets.md#unregistered-widgets) and [Per-field control](../guide/per-field-control.md).
