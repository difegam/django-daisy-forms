# Styled login form

## Problem

Django's `LoginView` renders `AuthenticationForm`. You want it styled with daisyUI, with a friendlier label and the "wrong password" message shown above the fields.

## Code

`AuthenticationForm` is a regular form, so `FORM_RENDERER` already styles it. Subclass it to change the username label through `daisy_fields`:

```python
# accounts/forms.py
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    daisy_fields = {
        "username": {"label": "Email"},
    }
```

```python
# accounts/urls.py
from django.contrib.auth.views import LoginView
from django.urls import path

from .forms import LoginForm

urlpatterns = [
    path(
        "login/",
        LoginView.as_view(authentication_form=LoginForm),
        name="login",
    ),
]
```

Django looks for `registration/login.html`. Render the form with `{{ form }}`:

```django
{# templates/registration/login.html #}
<form method="post" class="mx-auto flex max-w-sm flex-col gap-4">
  {% csrf_token %}
  {{ form }}
  <input type="hidden" name="next" value="{{ next }}">
  <button class="btn btn-primary" type="submit">Sign in</button>
</form>
```

## Result

A failed sign-in re-renders the form with the non-field error in an `alert` and a field error on the empty password. This is the output for a submission with a username and no password:

```html
<div class="fieldset">
<label class="fieldset-legend" for="id_username">Email<span class="text-error" aria-hidden="true"> *</span></label>

<input type="text" name="username" value="a" autofocus autocapitalize="none" autocomplete="username" maxlength="150" required class="input w-full" id="id_username">
</div>

<div class="fieldset">
<label class="fieldset-legend" for="id_password">Password<span class="text-error" aria-hidden="true"> *</span></label>
<ul class="text-error text-sm" id="id_password_error"><li>This field is required.</li></ul>
<input type="password" name="password" autocomplete="current-password" required aria-invalid="true" aria-describedby="id_password_error" class="input input-error w-full" id="id_password">
</div>
```

When the credentials are wrong, Django adds a non-field error, and `{{ form }}` renders it first:

```html
<div role="alert" class="alert alert-error alert-soft"><ul><li>Please enter a correct username and password. Note that both fields may be case-sensitive.</li></ul></div>
```

!!! tip

    `AuthenticationForm` names its field `username` even when you log in with an email address. Keep the field name and change only the label.

See [Per-field control](../guide/per-field-control.md) for the other `daisy_fields` options.
