# Template tags

`{% daisy_field %}` renders one bound field with per-field overrides. This page documents its full API. For a guided introduction, see [Per-field control](../guide/per-field-control.md).

## Loading the tag library

```django
{% load daisy_forms %}
```

## Basic syntax

```django
{% daisy_field <bound_field> [options] [attributes] %}
```

For example, with an `EmailField` named `email`:

```django
{% daisy_field form.email label="Work email" class+="input-sm" %}
```

```html
<div class="fieldset">
<label class="fieldset-legend" for="id_email">Work email<span class="text-error" aria-hidden="true"> *</span></label>
<input type="email" name="email" maxlength="320" class="input input-sm w-full" required id="id_email">
</div>
```

Option and attribute names are case-insensitive and rendered lowercased. The tag also accepts the same options in a form's [`daisy_fields`](../guide/per-field-control.md#declaring-options-on-the-form), except `widget_attrs`.

## Options

**label** — Overrides the label text:

```django
{% daisy_field form.email label="Work email" %}
```

**label_class** — Appends classes to the label or legend:

```django
{% daisy_field form.email label_class="font-semibold text-primary" %}
```

Affects the primary label for ordinary fields, the standalone label for checkbox/toggle fields, and the legend for grouped choices, but not individual choice option labels.

**wrapper_class** — Appends classes to the outer field group, leaving the widget's `class` available for control styling:

```django
{% daisy_field form.email wrapper_class="md:col-span-2" %}
```

**template** — Overrides the field template:

```django
{% daisy_field form.email template="daisy_forms/field_horizontal.html" %}
```

**choices** — Layout for radio/checkbox choices. Only accepts `inline`:

```django
{% daisy_field form.plan choices="inline" %}
```

Works only with RadioSelect and CheckboxSelectMultiple. Raises TemplateSyntaxError for unsupported widgets or values.

**prefix** — Text addon before the input:

```django
{% daisy_field form.price prefix="$" %}
```

Works only with stock, visible, single-line widgets rendered with daisyUI's input component. Raises TemplateSyntaxError for unsupported widgets.

**suffix** — Text addon after the input:

```django
{% daisy_field form.price suffix="USD" %}
```

Same restrictions as prefix.

Addon text is escaped. The addons copy the input's daisyUI size, color, and
error modifiers (`input-xs` to `input-xl`, `input-primary` and the other color
variants, `input-ghost`, `input-error`), so `class+="input-sm"` or a validation
error styles the whole group:

```django
{% daisy_field form.price prefix="$" suffix="USD" class+="input-sm" %}
```

**widget_attrs** — Applies a mapping of widget attributes, useful when a
template component forwards its remaining HTML attributes as a dictionary:

```django
{% daisy_field form.email widget_attrs=attrs %}
```

Keys follow the same rules as named widget attributes. Values must be strings,
numbers, or booleans; numbers render as strings, and `None` or `False` values
are omitted. `required` and `disabled` can't be `False`, because Django sets
them from the field after merging widget attributes. Names are lowercased, as
the HTML parser does, so `Class` merges into `class`. Alpine shorthands such as `@click` and `:class` are rejected; use
`x-bind:class`, and keep event handlers out of the mapping. `class` is appended to the widget's
existing classes, and Django renders/escapes the resulting widget attributes.
Field options such as `label` and `wrapper_class` cannot be set through this
mapping. Inline event handlers and package-managed attributes such as
`aria-describedby` and `aria-invalid` remain disallowed.

## Attributes

Any other keyword argument becomes a widget attribute:

```django
{% daisy_field form.email hx-post="/validate/email/" hx-trigger="blur" %}
{% daisy_field form.search placeholder="Search..." %}
{% daisy_field form.quantity min="1" max="100" %}
```

Use named attributes for simple cases and `widget_attrs` when the caller already
has a mapping, such as a Cotton component's `attrs` dictionary.

Both `class=` and `class+=` append to daisyUI classes:

```django
{% daisy_field form.email class="input-sm" %}
{% daisy_field form.email class+="input-sm" %}
```

The `+=` syntax is accepted for parity with django-widget-tweaks. It is rejected on any other attribute name. Hyphenated attributes work without special syntax:

```django
{% daisy_field form.email hx-post="/validate/email/" %}
{% daisy_field form.search data-testid="search-input" %}
```

## Disallowed attributes

The tag rejects inline event handlers (`on*`, `hx-on*`, `x-on*`, `x-init` with optional `data-` prefix) and managed attributes (`aria-invalid`, `aria-describedby`) to prevent security issues and conflicts. Attempting to use these raises a TemplateSyntaxError at template compile time:

```django
{% daisy_field form.email onclick="alert('hi')" %}
```

```text
TemplateSyntaxError: Attribute is not allowed: onclick
```

## Error handling

Errors fall in two groups. Argument errors surface when the template compiles:

| Usage                                  | Error                                                     |
| -------------------------------------- | --------------------------------------------------------- |
| `{% daisy_field %}`                    | `TemplateSyntaxError: daisy_field requires a bound field` |
| `foo` (no `=`)                         | `TemplateSyntaxError: Invalid daisy_field attribute: foo` |
| `onclick="..."`, `aria-invalid="..."`  | `TemplateSyntaxError: Attribute is not allowed: onclick`  |
| `label+="x"` (any name except `class`) | `TemplateSyntaxError: Only class supports +=`             |

Value errors surface when the field renders:

| Usage                                                                                        | Error                                                                                                                                                            |
| -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `form.nonexistent`                                                                           | `ValueError: {% daisy_field %} expected a bound field, got ''.`                                                                                                  |
| A field with a plain `BoundField` (opted out, or renderer not set)                           | `TemplateSyntaxError: {% daisy_field %} cannot be used on a field that opts out of DaisyBoundField ...`                                                          |
| `choices="grid"`                                                                             | `TemplateSyntaxError: choices must be set to 'inline'.`                                                                                                          |
| `choices="inline"` on a non-choice widget                                                    | `TemplateSyntaxError: choices='inline' requires a stock RadioSelect or CheckboxSelectMultiple widget.`                                                           |
| `prefix` or `suffix` on a hidden, checkbox, radio, textarea, file, or custom-template widget | `TemplateSyntaxError: prefix and suffix require a stock widget rendered with daisyUI's input component.`                                                         |
| `widget_attrs=` with a non-mapping or an unsupported value                                   | `TemplateSyntaxError: widget_attrs must resolve to a mapping.` and the other messages in [Troubleshooting](../guide/troubleshooting.md#widget_attrs-is-rejected) |

## How it works

The tag:

1. Parses the tag arguments
2. Validates that reserved names are used correctly
3. Rejects disallowed attributes
4. Creates a `copy.copy(bf)` with the overrides
5. Renders through `as_field_group()` (or the template override)

The tag never mutates the original form or bound field.

## Complete example

```django
{% load daisy_forms %}
<form method="post">
  {% csrf_token %}

  <fieldset>
    <legend>Account</legend>
    {% daisy_field form.email
        template="daisy_forms/field_horizontal.html"
        label="Work email"
        label_class="font-semibold"
        hx-post="/validate/email/"
        hx-trigger="blur"
        class+="input-sm" %}
  </fieldset>

  <fieldset>
    <legend>Plan</legend>
    {% daisy_field form.plan choices="inline" %}
  </fieldset>

  <fieldset>
    <legend>Pricing</legend>
    {% daisy_field form.price prefix="$" suffix="USD" %}
  </fieldset>

  <div class="flex gap-3">
    <button class="btn btn-primary" type="submit">Save</button>
  </div>
</form>
```

Next: [Templates](templates.md).
