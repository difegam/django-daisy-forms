# Getting started

Go from an empty Django project to a styled daisyUI form. This page walks through every step, and each step shows its result.

You need Python 3.12 or later, Django 5.2, 6.0, or 6.1, Tailwind CSS 4.1 or later, and daisyUI 5.0.36 or later.

## 1. Install the package

=== "uv"

    ```bash
    uv add django-daisy-forms
    ```

=== "pip"

    ```bash
    python -m pip install django-daisy-forms
    ```

## 2. Configure Django

Add `django.forms` and `daisy_forms` to `INSTALLED_APPS`, then point `FORM_RENDERER` at the daisy renderer:

```python
# settings.py

INSTALLED_APPS = [
    # ...
    "django.forms",  # (1)!
    "daisy_forms",
]

FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"  # (2)!
```

1. Django's `TemplatesSetting` renderer needs `django.forms` to find the package templates. This is a Django requirement.
2. [`FORM_RENDERER`](https://docs.djangoproject.com/en/stable/ref/settings/#form-renderer) selects the renderer for every form and formset.

Check the setup. The package registers its checks under Django's `templates` tag:

```bash
python manage.py check --tag templates
```

```text
System check identified no issues (0 silenced).
```

If something is missing, the check names it:

| Code               | Severity | Meaning                                          |
| ------------------ | -------- | ------------------------------------------------ |
| `daisy_forms.E001` | Error    | `django.forms` is missing from `INSTALLED_APPS`  |
| `daisy_forms.W001` | Warning  | `FORM_RENDERER` is not set to the daisy renderer |

## 3. Set up Tailwind CSS and daisyUI

The package emits daisyUI classes, and Tailwind removes any class it cannot find in your source files. Tailwind does not scan `site-packages`, so generate a source file that lists every class the package uses:

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
```

Create `static/src/input.css` next to it and import the generated file after Tailwind and daisyUI:

```css
/* static/src/input.css */
@import "tailwindcss";
@plugin "daisyui";
@import "./daisy-forms.css";
```

Install Tailwind and daisyUI, then build the stylesheet ([Tailwind CLI docs](https://tailwindcss.com/docs/installation/tailwind-cli), [daisyUI install](https://daisyui.com/docs/install/)):

```bash
npm install tailwindcss @tailwindcss/cli daisyui
npx @tailwindcss/cli -i static/src/input.css -o static/css/main.css
```

Load `static/css/main.css` from your base template with `{% static 'css/main.css' %}`. Commit `daisy-forms.css` and regenerate it after you upgrade the package. See the [Tailwind CSS guide](../guide/tailwind-css.md) for the CI `--check`.

!!! warning

    Skip this step and the form renders with the right classes but no styling.

## 4. Render your first form

Define a plain Django form. It needs no mixin and no base class:

```python
# forms.py
from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(help_text="As on your ID.")
    email = forms.EmailField()
    plan = forms.ChoiceField(
        choices=[("basic", "Basic"), ("pro", "Pro")],
        widget=forms.RadioSelect,
    )
```

Add a view and a template:

```python
# views.py
from django.shortcuts import render

from .forms import ContactForm


def contact(request):
    form = ContactForm(request.POST or None)
    if form.is_valid():
        ...  # save, then redirect
    return render(request, "contact.html", {"form": form})
```

```django
{# templates/contact.html #}
<form method="post">
  {% csrf_token %}
  {{ form }}
  <button class="btn btn-primary" type="submit">Send</button>
</form>
```

Run the dev server and open the page. Each field renders as a daisyUI `fieldset`. This is the `email` field:

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
  <input type="email" name="email" maxlength="320" required class="input w-full" id="id_email">
</div>
```

Submit an invalid email. The field gains an error list, `aria-invalid`, and the `input-error` class:

```html
<div class="fieldset">
  <label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
  <ul class="text-error text-sm" id="id_email_error"><li>Enter a valid email address.</li></ul>
  <input type="email" name="email" value="nope" maxlength="320" required aria-invalid="true" aria-describedby="id_email_error" class="input input-error w-full" id="id_email">
</div>
```

## 5. Level up

Continuing the example, configure rendering on the form itself. `daisy_fields` sets per-field options and `fieldsets` groups fields into sections:

```python
class ContactForm(forms.Form):
    name = forms.CharField(help_text="As on your ID.")
    email = forms.EmailField()
    plan = forms.ChoiceField(
        choices=[("basic", "Basic"), ("pro", "Pro")],
        widget=forms.RadioSelect,
    )

    fieldsets = (  # (1)!
        ("Account", {"fields": ("name", "email")}),
        ("Preferences", {"fields": ("plan",), "classes": ("collapse",)}),
    )
    daisy_fields = {"plan": {"choices": "inline"}}  # (2)!
```

1. A tuple inside `fields` renders a responsive row. `collapse` renders a `<details>` section that needs no JavaScript.
2. Options match the `{% daisy_field %}` tag. `choices="inline"` lays radio options out in a wrapping row.

The template does not change. `{{ form }}` now renders an "Account" `<fieldset>`, then a collapsible "Preferences" section with the plan options in a row.

To place labels beside controls, set the horizontal renderer on the form:

```python
from daisy_forms.renderers import DaisyHorizontalFormRenderer


class ContactForm(forms.Form):
    default_renderer = DaisyHorizontalFormRenderer
    ...
```

Labels stack above controls on narrow screens and sit beside them from the `md` breakpoint.

## Recap

- [x] Installed the package and added `django.forms` and `daisy_forms`.
- [x] Set `FORM_RENDERER` and ran `python manage.py check --tag templates`.
- [x] Generated `static/src/daisy-forms.css` and imported it after Tailwind and daisyUI.
- [x] Rendered a plain form with `{{ form }}`.
- [x] Grouped fields with `fieldsets` and `daisy_fields`.

If a form renders unstyled, see [Troubleshooting](../guide/troubleshooting.md).

Next: learn where to configure rendering in [Fundamentals](../guide/fundamentals.md).
