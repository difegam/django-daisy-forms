# 2. Per-field control

**Goal:** change one field without rewriting the form.

Continuing the example from [step 1](01-basics.md).

## In the template

Load the tag library and render a field with `{% daisy_field %}`. Pass a label, a placeholder, and an extra class:

```django
{% load daisy_forms %}
{% daisy_field form.email label="Work email" placeholder="you@example.com" class+="input-sm" %}
```

Result:

```html
<div class="fieldset">
<label class="fieldset-legend" for="id_email">Work email<span class="text-error" aria-hidden="true"> *</span></label>
<input type="email" name="email" maxlength="320" placeholder="you@example.com" class="input input-sm w-full" required id="id_email">
</div>
```

`class+=` appends to the daisyUI classes. Any other keyword becomes a widget attribute.

## On the form

Options in a template apply only where you write the tag. To make them apply wherever the field renders, including `{{ form }}`, declare `daisy_fields` on the form:

```python
class SignupForm(forms.Form):
    email = forms.EmailField()
    first_name = forms.CharField()
    last_name = forms.CharField()
    plan = forms.ChoiceField(choices=PLANS, widget=forms.RadioSelect)
    seats = forms.IntegerField(min_value=1)

    daisy_fields = {
        "email": {"label": "Work email", "placeholder": "you@example.com"},
        "plan": {"choices": "inline"},
        "seats": {"suffix": "seats"},
    }
```

`{{ form }}` now renders the plan choices in a row and the seats field with an addon:

```html
<div id="id_plan" class="flex flex-row flex-wrap gap-2"><label class="label" for="id_plan_0"><input type="radio" name="plan" value="basic" required class="radio" id="id_plan_0"> Basic</label>
<label class="label" for="id_plan_1"><input type="radio" name="plan" value="pro" required class="radio" id="id_plan_1"> Pro</label>
</div>
```

```html
<div class="join w-full"><input type="number" name="seats" min="1" required class="input join-item flex-1" id="id_seats"><span class="input join-item w-auto">seats</span></div>
```

!!! warning

    Inline event handlers such as `onclick` are rejected. An unknown field name in `daisy_fields` raises `ImproperlyConfigured`.

## Recap

- `{% daisy_field %}` customizes one field in one template.
- `daisy_fields` on the form customizes a field everywhere it renders.
- `choices="inline"` lays out radios in a row. `suffix` (and `prefix`) add a text addon.

See [Per-field control](../guide/per-field-control.md) for every option, and [Layouts & addons](../guide/layouts-addons.md) for the restrictions on addons and inline choices.

Next: [3. Fieldsets and rows](03-fieldsets-and-rows.md)
