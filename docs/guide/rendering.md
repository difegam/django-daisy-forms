# Rendering forms

Render a Django form with daisyUI markup by setting one renderer. Each widget gets the matching daisyUI class, and every field gets a label, help text, and error slot.

![A plain Django form is scanned into daisyUI markup while each widget is labelled with its class: EmailInput to input, RadioSelect to radio, Select to select, NativeDateInput to input, Toggle to toggle](../assets/demo/render.gif)

## Minimal example

=== "settings.py"

    ```python
    INSTALLED_APPS = [
        # ...
        "django.forms",
        "daisy_forms",
    ]

    FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
    ```

=== "forms.py"

    ```python
    from django import forms


    class ContactForm(forms.Form):
        email = forms.EmailField(help_text="We never share it.")
    ```

=== "template"

    ```django
    <form method="post">
      {% csrf_token %}
      {{ form }}
      <button class="btn btn-primary" type="submit">Send</button>
    </form>
    ```

The form needs no mixin or base class. `{{ form }}` renders each field like this:

```html
<div class="fieldset">
<label class="fieldset-legend" for="id_email">Email<span class="text-error" aria-hidden="true"> *</span></label>
<p class="label" id="id_email_helptext">We never share it.</p>
<input type="email" name="email" maxlength="320" required aria-describedby="id_email_helptext" class="input w-full" id="id_email">
</div>
```

For the same field after a failed submit, see [Validation & errors](validation.md).

!!! warning "Both settings are required"

    Without `django.forms` in `INSTALLED_APPS`, the check `daisy_forms.E001` fails. Without the `FORM_RENDERER` setting, forms render as plain Django markup and `daisy_forms.W001` warns. See [Troubleshooting](troubleshooting.md).

## How rendering works

When you set `FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"`, Django uses a custom renderer that:

1. Sets `bound_field_class = DaisyBoundField` — every `{{ form.field }}` becomes a `DaisyBoundField`
2. Sets `field_template_name = "daisy_forms/field.html"` — field groups use the package's template
3. Sets `form_template_name = "daisy_forms/form.html"` — forms use the package's template
4. Sets `formset_template_name = "daisy_forms/formset.html"` — formsets use the package's template

The `DaisyBoundField` looks up the widget's daisyUI class from a registry and applies it when the widget renders. Django's global widget templates are never overridden.

## Widget class mapping

Every Django widget gets a daisyUI component class:

| Django widget                                                         | daisyUI class | Example                                       |
| --------------------------------------------------------------------- | ------------- | --------------------------------------------- |
| `TextInput`, `EmailInput`, `URLInput`, `NumberInput`, `PasswordInput` | `input`       | `<input class="input">`                       |
| `Textarea`                                                            | `textarea`    | `<textarea class="textarea">`                 |
| `Select`                                                              | `select`      | `<select class="select">`                     |
| `CheckboxInput`                                                       | `checkbox`    | `<input type="checkbox" class="checkbox">`    |
| `RadioSelect`                                                         | `radio`       | `<input type="radio" class="radio">`          |
| `CheckboxSelectMultiple`                                              | `checkbox`    | `<input type="checkbox" class="checkbox">`    |
| `FileInput`, `ClearableFileInput`                                     | `file-input`  | `<input type="file" class="file-input">`      |
| `Toggle` (package widget)                                             | `toggle`      | `<input type="checkbox" class="toggle">`      |
| `NativeDateInput`                                                     | `input`       | `<input type="date" class="input">`           |
| `NativeTimeInput`                                                     | `input`       | `<input type="time" class="input">`           |
| `NativeDateTimeInput`                                                 | `input`       | `<input type="datetime-local" class="input">` |
| Any input with `type="range"`                                         | `range`       | `<input type="range" class="range">`          |

!!! note

    `HiddenInput` receives no class. Third-party or custom widgets that are not in the registry render unchanged inside the field wrapper.

## Field markup

Ordinary widgets use the `<div class="fieldset">` structure shown above. Widgets that Django renders as a group (`RadioSelect`, `CheckboxSelectMultiple`)
use a `<fieldset>` and `<legend>`:

```html
<fieldset class="fieldset" aria-describedby="id_plan_helptext">
<legend class="fieldset-legend">Plan<span class="text-error" aria-hidden="true"> *</span></legend>
<p class="label" id="id_plan_helptext">Change any time.</p>
<div id="id_plan" class="flex flex-col gap-2"><label class="label" for="id_plan_0"><input type="radio" name="plan" value="basic" required class="radio" id="id_plan_0"> Basic</label>
<label class="label" for="id_plan_1"><input type="radio" name="plan" value="pro" required class="radio" id="id_plan_1"> Pro</label>
</div>
</fieldset>
```

For single checkboxes and toggles, the control sits inside its label:

```html
<div class="fieldset">
<label class="label" for="id_terms"><input type="checkbox" name="terms" required class="checkbox" id="id_terms"> I accept the terms<span class="text-error" aria-hidden="true"> *</span></label>
</div>
```

See [Validation & errors](validation.md) for the markup of an invalid field.

## Element order

Fields follow this order:

1. Label (or legend for grouped choices)
2. Help text
3. Errors (when present)
4. Control

Single checkboxes and toggles put the control inside the label, followed by
help text and errors.

## Form markup

`DaisyFormRenderer` renders forms with `daisy_forms/form.html`, receiving Django's form rendering context: `errors` (non-field errors), `fields` (pairs of visible bound field and errors), and `hidden_fields`.

```django
--8<-- "src/daisy_forms/templates/daisy_forms/form.html"
```

## Formset markup

Formsets render the management form, non-form errors, then each form:

```django
--8<-- "src/daisy_forms/templates/daisy_forms/formset.html"
```

## Render one field or opt out

`{{ form.email }}` renders only the control. `{{ form.email.as_field_group }}` renders the label, help text, errors, and control. To change a single field, use [`{% daisy_field %}`](per-field-control.md). To leave a field with plain Django markup, see [Opting out](per-field-control.md#opting-out-of-the-tag).

## Custom widgets

Custom widgets not in the registry render inside the field wrapper without daisyUI classes. To style a custom widget, subclass a registered widget (for example `class MyInput(TextInput)`) or pass classes through widget `attrs`. A subclass that keeps its parent's stock template gets the parent's classes, and the effective input type still decides the component, so `class RangeInput(NumberInput): input_type = "range"` renders with `range`. Third-party widgets with custom templates are left unchanged.

See the [widget reference](../reference/widgets.md) for the registry source and [How rendering works](../concepts/how-rendering-works.md) for the rendering pipeline.

Next: [Validation & errors](validation.md).
