---
title: daisyUI 5 forms for Django
---

# daisyUI 5 forms for Django

Render daisyUI 5 markup from Django's own form renderer and `BoundField` APIs. Point one setting at the daisy renderer and your existing `{{ form }}` and `{{ formset }}` templates keep working.

<p align="center">
    <a href="https://pypi.org/project/django-daisy-forms/"><img alt="PyPI" src="https://img.shields.io/pypi/v/django-daisy-forms"></a>
    <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-44D19A">
    <img alt="Django 5.2 | 6.0 | 6.1" src="https://img.shields.io/badge/django-5.2%20%7C%206.0%20%7C%206.1-0C4B33">
    <img alt="daisyUI 5" src="https://img.shields.io/badge/daisyUI-5-FFC94A">
    <img alt="Tailwind CSS 4.1+" src="https://img.shields.io/badge/tailwind-4.1%2B-38BDF8">
    <a href="https://deepwiki.com/difegam/django-daisy-forms"><img alt="Ask DeepWiki" src="https://deepwiki.com/badge.svg"></a>
    <a href="https://github.com/difegam/django-daisy-forms/blob/main/LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/license-MIT-9B8CFF"></a>
</p>

<p align="center">
  <img alt="django-daisy-forms in 30 seconds: one setting turns a plain Django form into daisyUI, server errors render accessibly, a template tag customizes fields, and a generated Tailwind source file keeps the CSS in sync" src="assets/demo.gif" width="720">
</p>

## Why use it?

- **One setting.** Set `FORM_RENDERER` and every `{{ form }}`, `{{ formset }}`, and `{{ form.field.as_field_group }}` renders daisyUI markup. There is no `FormHelper` and no layout DSL. See [Rendering forms](guide/rendering.md).
- **Built on Django's APIs.** A class registry gives each widget its daisyUI component through a custom `BoundField`. Django's global widget templates are never overridden. See [How rendering works](guide/rendering.md#how-rendering-works).
- **The server has the final say.** Errors come from Django validation and use the `aria-invalid` and `aria-describedby` ids Django already generates. See [Validation & errors](guide/validation.md).
- **One tag for per-field control.** `{% daisy_field %}` merges classes, forwards `hx-*` attributes, and opts fields into horizontal layouts, inline choices, or text addons. See [Per-field control](guide/per-field-control.md).
- **CSS that can't drift.** A management command writes the Tailwind `@source inline()` file, and `--check` fails CI when it is out of date. See [Tailwind CSS](guide/tailwind-css.md).
- **Small footprint.** One runtime dependency, Django. Forms need no JavaScript; an optional script adds rows to dynamic formsets. See [Formsets](guide/formsets.md).

## Before and after

Without the package, `{{ form }}` renders unstyled Django markup. With it, the same form renders daisyUI components, and a layout is a form attribute or a tag option away.

![Default stacked form fields compared with horizontal labels, inline choices, and price addons](images/forms-before-after.png)

## Valid and invalid

A field that passes validation renders plain daisyUI markup:

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
  <p class="label" id="id_email_helptext">We never share it.</p>
  <input type="email" name="email" maxlength="320" required aria-describedby="id_email_helptext" class="input w-full" id="id_email">
</div>
```

The same field after Django rejects the value gains an error list, `aria-invalid`, an extended `aria-describedby`, and the `-error` class:

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
  <p class="label" id="id_email_helptext">We never share it.</p>
  <ul class="text-error text-sm" id="id_email_error"><li>Enter a valid email address.</li></ul>
  <input type="email" name="email" value="invalid" maxlength="320" required aria-invalid="true" aria-describedby="id_email_helptext id_email_error" class="input input-error w-full" id="id_email">
</div>
```

Your view and form code stay the same in both cases. See [Validation & errors](guide/validation.md).

## Quick start

Install the package:

=== "uv"

    ```bash
    uv add django-daisy-forms
    ```

=== "pip"

    ```bash
    python -m pip install django-daisy-forms
    ```

Add the apps and renderer to your Django settings:

```python
INSTALLED_APPS = [
    # ...
    "django.forms",
    "daisy_forms",
]

FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
```

Render `{{ form }}` as usual. Every field now renders with daisyUI markup. The [Getting started](getting-started/index.md) page takes you from install to a styled form, including the Tailwind CSS step.

## What you can do

Each capability below is a few lines. Follow the link for the full guide.

### Render any form

```django
<form method="post">
  {% csrf_token %}
  {{ form }}
  <button class="btn btn-primary" type="submit">Save</button>
</form>
```

See [Rendering forms](guide/rendering.md) and [Fundamentals](guide/fundamentals.md).

### Control one field

```django
{% load daisy_forms %}
{% daisy_field form.email class+="input-sm" hx-post="/validate/email/" hx-trigger="blur" %}
```

See [Per-field control](guide/per-field-control.md).

### Group fields into sections

```python
class SignupForm(forms.Form):
    fieldsets = (
        ("Account", {"fields": ("email", ("first_name", "last_name"))}),
        ("Preferences", {"fields": ("plan",), "classes": ("collapse",)}),
    )
    daisy_fields = {"plan": {"choices": "inline"}}
```

See [Layouts & addons](guide/layouts-addons.md).

### Lay out labels beside controls

```python
from daisy_forms.renderers import DaisyHorizontalFormRenderer


class ContactForm(forms.Form):
    default_renderer = DaisyHorizontalFormRenderer
```

See [Layouts & addons](guide/layouts-addons.md).

### Add and remove formset rows

```django
{% include "daisy_forms/formset_dynamic.html" with formset=formset %}
```

See [Formsets](guide/formsets.md).

### Validate with htmx

```django
{% daisy_field form.email hx-post="/validate/email/" hx-trigger="blur" %}
```

Return `422` with the re-rendered field group. See the [HTMX validation recipe](recipes/htmx-form-validation.md).

### Compose with Django Cotton

```django
{% daisy_field field widget_attrs=attrs %}
```

See [Django Cotton](guide/cotton.md).

### Keep Tailwind in sync

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
```

See [Tailwind CSS](guide/tailwind-css.md).

## Next steps

<div class="grid cards" markdown>

- :material-rocket-launch:{ .lg .middle } **Getting started**

    ______________________________________________________________________

    Install the package, configure the renderer, and render your first styled form.

    [:octicons-arrow-right-24: Getting started](getting-started/index.md)

- :material-book-open-variant:{ .lg .middle } **Guide**

    ______________________________________________________________________

    Learn how rendering, validation, per-field control, layouts, and themes work.

    [:octicons-arrow-right-24: Guide](guide/index.md)

- :material-code-tags:{ .lg .middle } **Reference**

    ______________________________________________________________________

    Widget classes, template tag API, override points, and management commands.

    [:octicons-arrow-right-24: Reference](reference/index.md)

- :material-chef-hat:{ .lg .middle } **Recipes**

    ______________________________________________________________________

    Practical examples including HTMX form validation.

    [:octicons-arrow-right-24: Recipes](recipes/index.md)

</div>

## Support

| Requirement  | Supported       |
| ------------ | --------------- |
| Python       | 3.12 or later   |
| Django       | 5.2, 6.0, 6.1   |
| Tailwind CSS | 4.1 or later    |
| daisyUI      | 5.0.36 or later |

<span class="dd-home"></span>
