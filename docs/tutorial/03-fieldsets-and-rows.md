# 3. Fieldsets and rows

**Goal:** group fields into sections, put two fields side by side, and fold away a section.

Continuing the example from [step 2](02-per-field-control.md).

## Add `fieldsets`

Add a `fieldsets` attribute to `SignupForm`. The shape matches the Django admin's:

```python
class SignupForm(forms.Form):
    # fields and daisy_fields as before

    fieldsets = (
        (
            "Account",
            {
                "fields": ("email", ("first_name", "last_name")),
                "description": "Used to sign in.",
            },
        ),
        ("Plan", {"fields": ("plan", "seats"), "classes": ("collapse",)}),
    )
```

- A tuple inside `fields` is a row. A row holds up to four fields.
- `"collapse"` in `classes` makes the section a collapsible `<details>`.

The template does not change. `{{ form }}` now renders sections.

## Result

The first section is a `fieldset` with a `legend`, the escaped description, and a two-column grid for the row:

```html
<fieldset class="fieldset">
<legend class="fieldset-legend">Account</legend>
<p class="label">Used to sign in.</p>
<!-- email field -->
<div class="grid gap-4 md:grid-cols-2"><div class="fieldset">
<label class="fieldset-legend" for="id_first_name">First name<span class="text-error" aria-hidden="true"> *</span></label>
<input type="text" name="first_name" required class="input w-full" id="id_first_name">
</div><div class="fieldset">
<label class="fieldset-legend" for="id_last_name">Last name<span class="text-error" aria-hidden="true"> *</span></label>
<input type="text" name="last_name" required class="input w-full" id="id_last_name">
</div></div>
</fieldset>
```

The second section is a daisyUI `collapse` on `<details>`, so it works without JavaScript. It opens by itself when one of its fields has an error:

```html
<details class="collapse collapse-arrow border border-base-300">
<summary class="collapse-title font-semibold">Plan</summary>
<div class="collapse-content"><!-- plan and seats fields --></div>
</details>
```

The grid columns apply from the `md` breakpoint. On narrow screens the two fields stack.

## When it goes wrong

An unknown or repeated field name, a malformed entry, or a row of more than four fields raises `ImproperlyConfigured` when the form renders:

```python
fieldsets = (("Account", {"fields": ("email", "nope")}),)  # unknown field
```

## Recap

- `fieldsets` groups fields into sections on the form, with no template changes.
- A tuple makes a row. `"collapse"` makes a section collapsible.
- Fields you do not list still render after the sections.

See [Layouts & addons](../guide/layouts-addons.md#fieldsets) for the full rules.

Next: [4. Horizontal layout and addons](04-horizontal-addons.md)
