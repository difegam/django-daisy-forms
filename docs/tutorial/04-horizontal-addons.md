# 4. Horizontal layout and addons

**Goal:** place labels beside controls, and keep the addon you added in step 2.

Continuing the example from [step 3](03-fieldsets-and-rows.md).

## Switch the renderer for one form

Set `default_renderer` on the form to use the horizontal renderer for this form only:

```python
from daisy_forms.renderers import DaisyHorizontalFormRenderer


class SignupForm(forms.Form):
    default_renderer = DaisyHorizontalFormRenderer

    # fields, daisy_fields and fieldsets as before
```

To make every form horizontal, set `FORM_RENDERER = "daisy_forms.renderers.DaisyHorizontalFormRenderer"` instead.

## Result

The email field now puts the label and control side by side from the `md` breakpoint. Below that, they stack:

```html
<div class="fieldset gap-2 md:flex md:flex-row md:items-start md:gap-6">
<label class="fieldset-legend md:w-48 md:shrink-0" for="id_email">Work email<span class="text-error" aria-hidden="true"> *</span></label>
<div class="flex min-w-0 flex-1 flex-col gap-2">
<input type="email" name="email" maxlength="320" placeholder="you@example.com" required class="input w-full" id="id_email"></div>
</div>
```

Two details to notice:

- The first name and last name row from step 3 keeps the stacked template. Fields in a row always use it.
- The seats addon from step 2 still renders, now inside the horizontal layout:

```html
<div class="join w-full"><input type="number" name="seats" min="1" required class="input join-item flex-1" id="id_seats"><span class="input join-item w-auto">seats</span></div>
```

## Mix layouts in one template

You can also pick the horizontal template for a single field:

```django
{% load daisy_forms %}
{% daisy_field form.email template="daisy_forms/field_horizontal.html" %}
```

![Before and after: default stacked form fields compared with horizontal labels, inline choices, and price addons](../images/forms-before-after.png)

## Recap

- `DaisyHorizontalFormRenderer` (per form or global) puts labels beside controls.
- `template="daisy_forms/field_horizontal.html"` does the same for one field.
- `prefix` and `suffix` addons work in both layouts.

See [Layouts & addons](../guide/layouts-addons.md) for restrictions on addons.

Next: [5. Formsets with JavaScript](05-formsets.md)
