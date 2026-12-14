# Fundamentals

This page builds one form and renders it three ways. Later guides continue with the same `ExampleForm`.

The first decision is where to configure rendering. You can set options on the form class, or in the template.

| Where          | How                                             | Use it for                                                           |
| -------------- | ----------------------------------------------- | -------------------------------------------------------------------- |
| Form level     | `daisy_fields`, `fieldsets`, `default_renderer` | Defaults that `{{ form }}` should honor everywhere the form renders. |
| Template level | `{% daisy_field %}`                             | A one-off tweak on a single page, such as an `hx-*` attribute.       |

You can combine both. Options from the tag layer on top of `daisy_fields`.

## 1. Define the form

A plain `forms.Form` works. It needs no mixin and no base class:

```python
# forms.py
from django import forms

from daisy_forms.widgets import Toggle


class ExampleForm(forms.Form):
    name = forms.CharField(help_text="As on your ID.")
    email = forms.EmailField()
    plan = forms.ChoiceField(
        choices=[("basic", "Basic"), ("pro", "Pro")],
        widget=forms.RadioSelect,
    )
    subscribe = forms.BooleanField(
        required=False, widget=Toggle, label="Send me product news"
    )
    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))
```

## 2. Render with `{{ form }}`

```django
<form method="post">
  {% csrf_token %}
  {{ form }}
  <button class="btn btn-primary" type="submit">Save</button>
</form>
```

Each field becomes a daisyUI `fieldset`. Django still renders the `<form>` tag and the CSRF token. The `name` and `plan` fields:

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_name">Name<span class="text-error" aria-hidden="true"> *</span></label>
  <p class="label" id="id_name_helptext">As on your ID.</p>
  <input type="text" name="name" required aria-describedby="id_name_helptext" class="input w-full" id="id_name">
</div>
<fieldset class="fieldset">
  <legend class="fieldset-legend">Plan<span class="text-error" aria-hidden="true"> *</span></legend>
  <div id="id_plan" class="flex flex-col gap-2">
    <label class="label" for="id_plan_0"><input type="radio" name="plan" value="basic" required class="radio" id="id_plan_0"> Basic</label>
    <label class="label" for="id_plan_1"><input type="radio" name="plan" value="pro" required class="radio" id="id_plan_1"> Pro</label>
  </div>
</fieldset>
```

The `subscribe` field is a `Toggle`, so it renders `class="toggle"` inside its label.

Submit it with `name="Ada"` and `email="nope"`. The `email` field now reports the error:

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
  <ul class="text-error text-sm" id="id_email_error"><li>Enter a valid email address.</li></ul>
  <input type="email" name="email" value="nope" maxlength="320" required aria-invalid="true" aria-describedby="id_email_error" class="input input-error w-full" id="id_email">
</div>
```

## 3. Add form-level options

Continuing the example, put reusable defaults on the form with `daisy_fields`. Keys are field names, and values take the same options as the `{% daisy_field %}` tag:

```python
class ExampleForm(forms.Form):
    ...  # fields as above

    daisy_fields = {
        "plan": {"choices": "inline"},
        "notes": {"label": "Anything else?"},
    }
```

`{{ form }}` now lays the plan options in a row (`flex flex-row flex-wrap gap-2`) and labels `notes` "Anything else?". The template did not change.

Unknown field names raise `ImproperlyConfigured`:

=== "Valid"

    ```python
    daisy_fields = {"plan": {"choices": "inline"}}
    ```

=== "Invalid"

    ```python
    daisy_fields = {"missing": {}}  # ImproperlyConfigured: ... names unknown fields: missing.
    ```

`daisy_fields` also accepts `class`, `label_class`, `prefix`, `suffix`, and widget attributes such as `hx-post`. Inline event handlers are rejected. See [Per-field control](per-field-control.md).

## 4. Tweak a field in the template

For a one-off change on one page, load the tag library and render the field yourself:

```django
{% load daisy_forms %}
{% daisy_field form.email class+="input-sm" hx-post="/validate/email/" hx-trigger="blur" %}
```

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
  <input type="email" name="email" maxlength="320" class="input input-sm w-full" hx-post="/validate/email/" hx-trigger="blur" required id="id_email">
</div>
```

`class+=` merges with the daisyUI classes, and the other names become widget attributes. Use the tag when only this page needs the change. Use `daisy_fields` when every render of the form should.

## What you get

- **daisyUI classes** per widget (`input`, `radio`, `toggle`, `textarea`), picked from a registry.
- **`-error` variants** such as `input-error` when validation fails.
- **`aria-invalid` and `aria-describedby`** wired to the help text and error ids.
- **Escaped help text and errors**, unless you mark help text safe.
- **CSRF left to Django.** You keep writing the `<form>` tag and `{% csrf_token %}`.

## Where to go next

Fieldsets, horizontal layouts, formsets, and Cotton build on the same form. Each page opens with the problem and the code that solves it.

- [Layouts & addons](layouts-addons.md) covers horizontal fields, inline choices, text addons, and `fieldsets`.
- [Formsets](formsets.md) covers dynamic rows.
- [Django Cotton](cotton.md) covers app-owned field components.

Next: read [Rendering forms](rendering.md) for the full widget mapping.
