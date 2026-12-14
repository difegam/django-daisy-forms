# Inline radio and checkbox groups

## Problem

`RadioSelect` and `CheckboxSelectMultiple` stack their options vertically. For two or three short choices you want a single wrapping row.

## Code

Add `choices="inline"` to the field. Set it in the form to apply everywhere the form renders:

```python
from django import forms


class PlanForm(forms.Form):
    plan = forms.ChoiceField(
        choices=[("free", "Free"), ("pro", "Pro")],
        widget=forms.RadioSelect,
    )
    features = forms.MultipleChoiceField(
        choices=[("api", "API"), ("sso", "SSO")],
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    daisy_fields = {
        "plan": {"choices": "inline"},
        "features": {"choices": "inline"},
    }
```

Or set it for one page in the template:

```django
{% load daisy_forms %}
{% daisy_field form.plan choices="inline" %}
{% daisy_field form.features choices="inline" %}
```

## Result

The options sit in a `flex-row flex-wrap` container instead of `flex-col`:

```html
<fieldset class="fieldset">
<legend class="fieldset-legend">Features</legend>

<div id="id_features" class="flex flex-row flex-wrap gap-2"><label class="label" for="id_features_0"><input type="checkbox" name="features" value="api" class="checkbox" id="id_features_0"> API</label>
<label class="label" for="id_features_1"><input type="checkbox" name="features" value="sso" class="checkbox" id="id_features_1"> SSO</label>

</div>
</fieldset>
```

## Edge cases

`choices` accepts only `"inline"` and only works on stock `RadioSelect` and `CheckboxSelectMultiple` widgets. Anything else raises `TemplateSyntaxError` when the field renders:

```django
{% daisy_field form.country choices="inline" %}
```

```text
choices='inline' requires a stock RadioSelect or CheckboxSelectMultiple widget.
```

Use a `RadioSelect` widget on that field, or leave the choices stacked. A single checkbox needs no option, because it already renders inside its label.

See [Layouts & addons](../guide/layouts-addons.md#inline-choices).
