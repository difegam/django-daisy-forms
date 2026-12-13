# Per-field control

For one-off fields, the `{% daisy_field %}` template tag lets you customize classes, labels, templates, and attributes without touching the form class.

![The daisy_field tag renders an input with input-sm and hx attributes, then a field with onclick fails with TemplateSyntaxError: Attribute is not allowed: onclick](../assets/demo/field.gif)

## Basic usage

Load the tag library and pass the bound field:

```django
{% load daisy_forms %}
{% daisy_field form.email %}
```

## Adding classes

Use `class=` or `class+=` to append daisyUI classes:

```django
{% daisy_field form.email class+="input-sm" %}
{% daisy_field form.bio class+="textarea-lg" %}
```

Both `class=` and `class+=` append to the daisyUI classes. The `+=` syntax is accepted for parity with django-widget-tweaks.

## Passing attributes

Any other keyword argument becomes a widget attribute:

```django
{% daisy_field form.email hx-post="/validate/email/" hx-trigger="blur" %}
{% daisy_field form.search placeholder="Search..." %}
{% daisy_field form.quantity min="1" max="100" %}
```

Hyphenated attributes like `hx-post` work without special syntax.

## Overriding the label

Use `label=` to change the label text:

```django
{% daisy_field form.email label="Work email" %}
```

## Styling the label

Use `label_class=` to append classes to the label or legend:

```django
{% daisy_field form.email label_class="font-semibold text-primary" %}
```

`label_class` affects:

- The primary label for ordinary fields
- The standalone label for checkbox/toggle fields
- The legend for grouped choices (radio, checkbox group)

It does **not** affect individual choice option labels.

!!! note

    Since `label_class` is supplied by your project, include custom classes in your Tailwind scan or safelist.

## Overriding the template

Use `template=` to change the field template:

```django
{% daisy_field form.email template="daisy_forms/field_horizontal.html" %}
```

See [Layouts & addons](layouts-addons.md) for details on the horizontal template.

## Declaring options on the form

`{% daisy_field %}` options only apply where you use the tag. To apply them whenever a field renders, including `{{ form }}` and `fieldsets`, declare a `daisy_fields` mapping on the form:

```python
class PricingForm(forms.Form):
    daisy_fields = {
        "email": {"hx-post": "/validate/email/", "hx-trigger": "blur"},
        "price": {"prefix": "$", "suffix": "USD", "class": "input-sm"},
        "plan": {"choices": "inline"},
    }
```

The keys are field names and the values take the same field options as the tag: `label`, `label_class`, `wrapper_class`, `template`, `choices`, `prefix`, `suffix`, `class`, and named widget attributes. `class` appends to the daisyUI control classes; `wrapper_class` appends to the outer field group. Widget attributes such as `hx-post` stay on the control. A `{% daisy_field %}` tag on the same field adds its options on top. `widget_attrs` is a template-tag option for mapping-based component adapters such as Cotton and raises `ImproperlyConfigured` in `daisy_fields`; declare persistent attributes as flat keys or in the field's widget `attrs`.

The tag's rules apply. An unknown field name, a non-mapping value, an inline handler (`on*`, `hx-on*`, `x-on*`, `x-init`), or `aria-invalid`/`aria-describedby` raises `ImproperlyConfigured` when the field is first accessed.

## Reserved options

The following names are reserved and do not become widget attributes:

| Option          | Purpose                                    |
| --------------- | ------------------------------------------ |
| `label`         | Overrides label text                       |
| `label_class`   | Appends classes to the label or legend     |
| `wrapper_class` | Appends classes to the outer field group   |
| `template`      | Overrides the field template               |
| `choices`       | Layout for radio/checkbox choices (inline) |
| `prefix`        | Text addon before the input                |
| `suffix`        | Text addon after the input                 |

To set the HTML `prefix` attribute (RDFa), use widget `attrs` instead:

```python
email = forms.EmailField(
    widget=forms.EmailInput(attrs={"prefix": "something"}),
)
```

## Disallowed attributes

The tag rejects inline event handlers (`on*`, `hx-on*`, `x-on*`, `x-init` with optional `data-` prefix) and managed attributes (`aria-invalid`, `aria-describedby`) to prevent security issues and conflicts. Attempting to use these raises a `TemplateSyntaxError` when the template compiles:

```django
{% daisy_field form.email onclick="alert('hi')" %}
```

```text
TemplateSyntaxError: Attribute is not allowed: onclick
```

## Invalid field names

Passing a non-bound-field argument raises a `ValueError` at render time:

```django
{% daisy_field form.nonexistent %}
```

```text
ValueError: {% daisy_field %} expected a bound field, got ''.
```

## How it works

The tag renders a copy of the bound field with overrides. It never mutates the form:

1. Parses the tag arguments
2. Validates that reserved names are used correctly
3. Rejects disallowed attributes
4. Creates a `copy.copy(bf)` with the overrides
5. Renders through `as_field_group()` (or the template override)

## Opting out of the tag

Set `bound_field_class` on a field to opt out of daisy rendering:

```python
from django import forms
from django.forms import BoundField


class MyForm(forms.Form):
    email = forms.EmailField()
    email.bound_field_class = BoundField  # Opt out
```

Render opted-out fields with `{{ field }}` instead of `{% daisy_field %}`. Passing an opted-out field to the tag raises a `TemplateSyntaxError`.
