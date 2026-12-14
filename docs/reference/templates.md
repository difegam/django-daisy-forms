# Templates

Override any package template by placing a file with the same name in your project. This page lists every template, its context, and its source.

## Override mechanism

Create a file with the same name in a directory listed in your `TEMPLATES` `DIRS`. For example, to override the field template, add `templates/daisy_forms/field.html`:

```python
# settings.py
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
    },
]
```

`DIRS` is searched before app directories, so your file wins. To change the template for one field only, use the tag's `template=` option instead.

Template names are public API. Renaming them is a breaking change.

## Form templates

The listings below are included from the package source and always match the released templates.

**daisy_forms/form.html** — Renders a form. The context includes `errors` (non-field errors), `fields` (pairs of visible bound field and errors), and `hidden_fields`.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/form.html"
```

**daisy_forms/fieldset.html** — Renders one entry of a form's `fieldsets`: a titled `<fieldset>`, a collapsible `<details>`, or bare rows for the trailing group of unlisted fields. The `fieldset` context variable has `title`, `description`, `rows`, `collapsible`, `extra_class`, and `has_errors`.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/fieldset.html"
```

**daisy_forms/\_fieldset_rows.html** — Renders a fieldset's rows. A row with several fields is wrapped in its `grid_class`.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/_fieldset_rows.html"
```

**daisy_forms/formset.html** — Renders a formset: the management form, non-form errors, then each form.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/formset.html"
```

**daisy_forms/formset_dynamic.html** and **daisy_forms/formset_table.html** — Opt-in formsets for `daisy_forms/js/formset.js`, as cards or as table rows. See [Formsets](../guide/formsets.md). They share these partials:

- `_formset_wrapper.html` renders the `data-daisy-formset` wrapper, with translated labels as data attributes, the management form, non-form errors, the layout body (`_formset_cards.html` or `_formset_table_body.html`), the Add button, and the live region.
- `_formset_card.html` renders one form as a card.
- `_formset_row.html` renders one form as a `<tbody>`, and `_formset_cell.html` one field as a cell labelled by its header (through the `{% daisy_cell %}` tag).

```django
--8<-- "src/daisy_forms/templates/daisy_forms/_formset_wrapper.html"
```

## Field templates

**daisy_forms/field.html** — The default field template. Single checkboxes and toggles render the control inside a label. Grouped choices use fieldset and legend. Other widgets get a fieldset-legend label followed by help text, errors, and the control.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/field.html"
```

**daisy_forms/\_field_meta.html** — Renders help text and errors with the `{id}_helptext` and `{id}_error` ids that Django's aria-describedby references. Both field templates include it. If you override a field template, include it or render equivalent markup.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/_field_meta.html"
```

**daisy_forms/field_horizontal.html** — The opt-in horizontal layout. Label and control stack on narrow screens and sit side by side from the md breakpoint. Use with:

```django
{% daisy_field form.email template="daisy_forms/field_horizontal.html" %}
```

```django
--8<-- "src/daisy_forms/templates/daisy_forms/field_horizontal.html"
```

`DaisyHorizontalFormRenderer` uses this template for every field.

## Widget templates

The renderer swaps these in on a copy of stock RadioSelect, CheckboxSelectMultiple, and ClearableFileInput widgets. Widgets with custom templates are left unchanged.

**daisy_forms/widgets/radio.html** — Renders RadioSelect as a vertical list.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/radio.html"
```

**daisy_forms/widgets/radio_option.html** — Renders a single radio option inside its label.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/radio_option.html"
```

**daisy_forms/widgets/radio_inline.html** — Used for `choices="inline"`: options in a wrapping row.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/radio_inline.html"
```

**daisy_forms/widgets/checkbox_select.html** — Renders `CheckboxSelectMultiple` as a vertical list.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/checkbox_select.html"
```

**daisy_forms/widgets/checkbox_option.html** — Renders a single checkbox option inside its label.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/checkbox_option.html"
```

**daisy_forms/widgets/checkbox_select_inline.html** — Used for `choices="inline"`: options in a wrapping row.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/checkbox_select_inline.html"
```

**daisy_forms/widgets/\_optgroups.html** — Shared by the four choice templates. Renders each optgroup as `role="group"` labelled by its heading (`aria-label` when the field has no id), and ungrouped options directly.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/_optgroups.html"
```

**daisy_forms/widgets/clearable_file_input.html** — Renders ClearableFileInput with the current file link and clear checkbox.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/widgets/clearable_file_input.html"
```

## Overriding templates

When overriding: preserve aria-describedby, aria-invalid, and id attributes for accessibility. Include `_field_meta.html` or replace it with equivalent help text and error rendering. Use the correct daisyUI component classes and layout classes. Escape user input and never use |safe on labels, help text, errors, or values.

## Template context

Field templates receive a `field` variable that is a `DaisyBoundField` instance. Available attributes:

- `field.label` — the label text
- `field.label_class` — classes to append to the label (set by `{% daisy_field %}`)
- `field.wrapper_class` — classes to append to the outer field group
- `field.help_text` — help text
- `field.errors` — error list
- `field.auto_id` — the auto-generated ID
- `field.id_for_label` — the ID to use for the label's `for` attribute
- `field.aria_describedby` — the `aria-describedby` value (space-separated IDs)
- `field.use_fieldset` — whether to use `<fieldset>` (True for radio/checkbox groups)
- `field.field.required` — whether the field is required
- `field.field.widget` — the widget instance

Next: [Widgets](widgets.md).
