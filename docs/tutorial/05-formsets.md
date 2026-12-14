# 5. Formsets with JavaScript

**Goal:** let people add and remove teammate rows on the signup page.

Continuing the example from [step 4](04-horizontal-addons.md).

## Define the formset

Use a formset class that points at the dynamic template:

```python
from django.forms import BaseFormSet, formset_factory


class TeammateForm(forms.Form):
    email = forms.EmailField()


class TeammateFormSet(BaseFormSet):
    template_name = "daisy_forms/formset_dynamic.html"


TeammatesFormSet = formset_factory(TeammateForm, formset=TeammateFormSet, extra=1)
```

## Render it and load the script

Render `{{ formset }}` inside the same `<form>` as `SignupForm`, then load the script once on the page:

```django
{% load static %}
<form method="post">
  {% csrf_token %}
  {{ form }}
  <h2>Teammates</h2>
  {{ teammates }}
  <button class="btn btn-primary" type="submit">Sign up</button>
</form>
<script src="{% static 'daisy_forms/js/formset.js' %}" defer></script>
```

The script needs `django.contrib.staticfiles` or another way to serve the file.

## Result

The formset renders the management form, each form in a daisyUI `card`, a `<template>` the script clones, and an Add button:

```html
<div data-daisy-formset data-prefix="form" class="flex flex-col gap-4">
<input type="hidden" name="form-TOTAL_FORMS" value="1" id="id_form-TOTAL_FORMS"><!-- other management fields -->
<div class="flex flex-col gap-4" data-daisy-formset-forms>
<div class="card card-border bg-base-100" data-daisy-formset-form>
<div class="card-body gap-2" data-daisy-formset-body><div class="fieldset">
<label class="fieldset-legend" for="id_form-0-email">Email<span class="text-error" aria-hidden="true"> *</span></label>
<input type="email" name="form-0-email" maxlength="320" class="input w-full" id="id_form-0-email">
</div></div>
<div class="card-actions justify-end px-6 pb-4"><button type="button" class="btn btn-ghost btn-sm" data-daisy-formset-remove hidden>Remove</button></div>
</div>
</div>
<template data-daisy-formset-template><!-- same card with __prefix__ --></template>
<div><button type="button" class="btn btn-soft btn-sm" data-daisy-formset-add hidden>Add another</button></div>
<p class="sr-only" role="status" aria-live="polite" data-daisy-formset-status></p>
</div>
```

(Attributes for labels and messages are trimmed from this excerpt.) The Add and Remove buttons carry `hidden` until the script loads. With the script, Add clones the template and increments `TOTAL_FORMS`. Remove deletes an unsaved row and renumbers the rest. A polite live region announces each change.

Without JavaScript, the buttons stay hidden and the formset submits exactly as `{{ formset }}` would.

!!! note

    Extra forms render without the `required` attribute, which is Django's default for formset extras. Validation still runs on the server.

## Recap

- Set `template_name` on the formset to `daisy_forms/formset_dynamic.html`.
- Load `daisy_forms/js/formset.js` once. It is plain JavaScript with no dependencies.
- Forms in a formset use their own `fieldsets` and `daisy_fields`.

You now have the whole `SignupForm`. For a table layout, `can_delete`, events, and translations, see the [Formsets guide](../guide/formsets.md).

Next: [Fundamentals](../guide/fundamentals.md) explains when to use form-level or template-level options, and the [Guide](../guide/index.md) covers each feature in depth.
