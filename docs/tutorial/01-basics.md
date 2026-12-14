# 1. Basics

**Goal:** render a plain Django form with daisyUI markup and no template changes.

## Configure the renderer

Add both apps and the renderer to your settings. `django.forms` must be listed so Django finds the package's templates.

```python
INSTALLED_APPS = [
    # ...
    "django.forms",
    "daisy_forms",
]

FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
```

## Define the form

This is the form you will extend through the tutorial:

```python
from django import forms

PLANS = [("basic", "Basic"), ("pro", "Pro")]


class SignupForm(forms.Form):
    email = forms.EmailField()
    first_name = forms.CharField()
    last_name = forms.CharField()
    plan = forms.ChoiceField(choices=PLANS, widget=forms.RadioSelect)
    seats = forms.IntegerField(min_value=1)
```

## Render it

Your template does not change. Use `{{ form }}` as usual:

```django
<form method="post">
  {% csrf_token %}
  {{ form }}
  <button class="btn btn-primary" type="submit">Sign up</button>
</form>
```

## Result

Each field renders in a daisyUI `fieldset`. The email field looks like this:

```html
<div class="fieldset">
<label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
<input type="email" name="email" maxlength="320" required class="input w-full" id="id_email">
</div>
```

The radio field renders as a `fieldset` with a `legend` and one `radio` per choice:

```html
<fieldset class="fieldset">
<legend class="fieldset-legend">Plan<span class="text-error" aria-hidden="true"> *</span></legend>
<div id="id_plan" class="flex flex-col gap-2"><label class="label" for="id_plan_0"><input type="radio" name="plan" value="basic" required class="radio" id="id_plan_0"> Basic</label>
<label class="label" for="id_plan_1"><input type="radio" name="plan" value="pro" required class="radio" id="id_plan_1"> Pro</label>
</div>
</fieldset>
```

## Errors come for free

Submit the form with a bad email, and the field gains `input-error`, `aria-invalid`, and an error list that `aria-describedby` points to:

```html
<input type="email" name="email" value="x" maxlength="320" required aria-invalid="true" aria-describedby="id_email_error" class="input input-error w-full" id="id_email">
```

## Recap

- `FORM_RENDERER` makes every `{{ form }}` render with daisyUI classes.
- You wrote no template markup per field.
- Errors, `required` markers, and ARIA attributes are handled for you.

See [Rendering](../guide/rendering.md) for the renderer options.

Next: [2. Per-field control](02-per-field-control.md)
