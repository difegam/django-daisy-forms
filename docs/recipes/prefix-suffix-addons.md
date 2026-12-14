# Prefix and suffix addons

## Problem

You want a currency symbol before a price input and a unit after a weight input, rendered as one joined control.

## Code

Use `prefix` and `suffix`. In the form:

```python
from django import forms


class ProductForm(forms.Form):
    price = forms.DecimalField()
    weight = forms.DecimalField()

    daisy_fields = {
        "price": {"prefix": "$", "suffix": "USD"},
        "weight": {"suffix": "kg"},
    }
```

Or in the template:

```django
{% load daisy_forms %}
{% daisy_field form.price prefix="$" suffix="USD" %}
{% daisy_field form.weight suffix="kg" %}
```

## Result

The input and addons are wrapped in a daisyUI `join`. The input loses `w-full` and gains `join-item flex-1`:

```html
<div class="join w-full"><span class="input join-item w-auto">$</span><input type="number" name="price" step="any" required class="input join-item flex-1" id="id_price"><span class="input join-item w-auto">USD</span></div>
```

Size and color modifiers carry over to the addons, so `class+="input-sm"` makes all three parts small:

```django
{% daisy_field form.price prefix="$" class+="input-sm" %}
```

When the field is invalid, the input gets `input-error` and the `aria-invalid` attributes as usual.

## Edge cases

- Addon text is escaped. It cannot contain HTML or icons. To use an icon, override the field template.
- `prefix` and `suffix` work only on stock single-line inputs: text, email, URL, number, password, and the native date and time widgets. They raise `TemplateSyntaxError` on checkboxes, radios, file inputs, hidden inputs, `Textarea`, and `Select`.

See [Layouts & addons](../guide/layouts-addons.md#text-addons).
