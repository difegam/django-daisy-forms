<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/logo-dark.svg">
    <img alt="django-daisy-forms" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/logo.svg" width="420">
  </picture>
</p>

<h3 align="center">daisyUI 5 forms for Django.</h3>

<p align="center">
  Render daisyUI 5 markup from Django's own form renderer and <code>BoundField</code>
  APIs. Point one setting at the daisy renderer and your existing
  <code>{{ form }}</code> and <code>{{ formset }}</code> templates keep working.
</p>

<p align="center">
  <a href="https://pypi.org/project/django-daisy-forms/"><img alt="PyPI" src="https://img.shields.io/pypi/v/django-daisy-forms"></a>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/python-3.12%2B-44D19A">
  <img alt="Django 5.2 | 6.0 | 6.1" src="https://img.shields.io/badge/django-5.2%20%7C%206.0%20%7C%206.1-0C4B33">
  <img alt="daisyUI 5" src="https://img.shields.io/badge/daisyUI-5-FFC94A">
  <img alt="Tailwind CSS 4.1+" src="https://img.shields.io/badge/tailwind-4.1%2B-38BDF8">
  <a href="https://difegam.github.io/django-daisy-forms/"><img alt="Documentation" src="https://img.shields.io/badge/docs-difegam.github.io-4F46E5"></a>
  <a href="https://github.com/difegam/django-daisy-forms/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/difegam/django-daisy-forms/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://deepwiki.com/difegam/django-daisy-forms"><img alt="Ask DeepWiki" src="https://img.shields.io/badge/Ask-DeepWiki-20B2AA"></a>
  <a href="https://github.com/difegam/django-daisy-forms/blob/main/LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/license-MIT-9B8CFF"></a>
</p>

<p align="center">
  <a href="https://difegam.github.io/django-daisy-forms/"><strong>Documentation</strong></a> ·
  <a href="#quickstart">Quickstart</a> ·
  <a href="#why-django-daisy-forms">Why</a> ·
  <a href="#agent-skill">Agent skill</a> ·
  <a href="#features">Features</a> ·
  <a href="#layouts-and-addons">Layouts</a> ·
  <a href="#formsets">Formsets</a> ·
  <a href="#support">Support</a> ·
  <a href="#development">Development</a>
</p>

<p align="center">
  <img alt="django-daisy-forms in 30 seconds: one setting turns a plain Django form into daisyUI, server errors render accessibly, a template tag customizes fields, and a generated Tailwind source file keeps the CSS in sync" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo.gif" width="720">
</p>

## Quickstart

Install the package with uv or pip:

```bash
uv add django-daisy-forms
# or
python -m pip install django-daisy-forms
```

Configure the renderer in the project settings. Django's
[`FORM_RENDERER`](https://docs.djangoproject.com/en/stable/ref/settings/#form-renderer)
setting selects the renderer used by every form and formset:

```python
INSTALLED_APPS = [
    # ...
    "django.forms",
    "daisy_forms",
]

FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
```

Then render `{{ form }}` as usual. `python manage.py check` reports
`daisy_forms.E001` when `django.forms` is missing from `INSTALLED_APPS`, and
`daisy_forms.W001` when `FORM_RENDERER` is not the daisy renderer.

Read the [full documentation](https://difegam.github.io/django-daisy-forms/) for guides on rendering, validation,
per-field control, layouts, formsets, Tailwind CSS, themes, and Django Cotton,
plus the API reference and troubleshooting.

## Why django-daisy-forms

- **One setting.** `FORM_RENDERER` switches every `{{ form }}`, `{{ formset }}`
  and `{{ form.field.as_field_group }}` to daisyUI markup. No FormHelper and
  no layout DSL; sections come from an admin-style `fieldsets` attribute.
- **Built on Django's APIs.** A class registry gives each widget its daisyUI
  component through a custom `BoundField`. Django's global widget templates are
  never overridden, and widgets with their own templates are left alone.
- **The server has the final say.** Errors come from Django validation and use
  the same `aria-invalid` and `aria-describedby` ids Django already generates.
- **One tag for per-field control.** `{% daisy_field %}` merges classes, passes
  attributes such as `hx-*` (including validated Cotton `attrs` mappings), and
  opts fields into horizontal layouts, inline choices, or text addons. It keeps
  widget `class` separate from outer `wrapper_class` and refuses inline event
  handlers.
- **CSS that can't drift.** A management command writes the Tailwind
  `@source inline()` file, and `--check` fails CI when it is out of date.
- **Small footprint.** One runtime dependency, Django. Forms need no
  JavaScript; an optional script adds rows to dynamic formsets.

Django Cotton is optional. See the [Cotton integration guide](docs/guide/cotton.md)
for an app-owned field component pattern.

## Agent skill

Install the `django-daisy-forms` skill to teach Claude Code and Codex agents how
to set up the package, write forms with `{% daisy_field %}`, wire Tailwind, add
htmx validation, and review existing templates:

```bash
npx skills add difegam/django-daisy-forms --skill django-daisy-forms \
    --agent claude-code \
    --agent codex
```

Add `--global` to install it for your user account instead of this project:

```bash
npx skills add difegam/django-daisy-forms --skill django-daisy-forms \
    --agent claude-code \
    --agent codex --global
```

Agents load the skill when they work on Django forms. You can also call it with
a mode and an optional path, such as `/django-daisy-forms setup` or
`/django-daisy-forms review templates/`. The modes are `setup`, `form`,
`tailwind`, `htmx`, and `review`. The skill's version matches the package
release it documents; run `npx skills update django-daisy-forms` after upgrading
the package. Installing the skill only adds agent instructions, so install the
package itself as shown in the [Quickstart](#quickstart). See
[AI integration](https://difegam.github.io/django-daisy-forms/ai-integration/#agent-skill)
for details.

## Features

### Rendering

Each Django widget gets its daisyUI component class: `input`, `textarea`,
`select`, `checkbox`, `radio`, `toggle`, `file-input`, and `range`. Fields with
errors also get the matching `-error` variant. `daisy_forms.widgets` adds
`Toggle` plus native `NativeDateInput`, `NativeTimeInput`, and
`NativeDateTimeInput` widgets. Help text is escaped unless it is marked safe.

<p align="center">
  <img alt="A plain Django form is scanned into daisyUI markup while each widget is labelled with its class: EmailInput to input, RadioSelect to radio, Select to select, NativeDateInput to input, Toggle to toggle" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/render.gif" width="880">
</p>

### Validation

Server-side validation stays authoritative. Invalid fields render with
`aria-invalid="true"`, error lists use the `{id}_error` ids that
`aria-describedby` references, and controls switch to their `-error` class.
When using htmx, return a `422` with the re-rendered field group; no htmx
dependency is required. For whole-form submissions, see the
[HTMX validation recipe](https://github.com/difegam/django-daisy-forms/blob/main/docs/recipes/htmx-form-validation.md).

<p align="center">
  <img alt="Submitting an invalid email returns 422 and the form re-renders with input-error, aria-invalid, and aria-describedby; fixing the email and choosing a plan returns 200" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/validate.gif" width="880">
</p>

### Per-field control

For one-off fields, load the tag library and pass normal widget attributes:

```django
{% load daisy_forms %}
{% daisy_field form.email class+="input-sm" hx-post="/validate/email/" hx-trigger="blur" %}
```

`class+=` merges with the daisyUI classes, and `label=` and `template=`
override the label and the field template. `label_class=` appends classes to
the field's main label (or choice-group legend); it does not style individual
choice labels. The package's default and horizontal templates render it;
custom field templates must use `field.label_class` themselves. Add the class
to your Tailwind source or safelist if your project does not otherwise use it.
Every other name becomes a widget attribute except `label`, `label_class`,
`wrapper_class`, `template`, `choices`, `prefix`, and `suffix`. Use
`widget_attrs=attrs` when a template component already has a mapping of
attributes to forward to the widget. Its keys and values are validated and
rendered by Django; it cannot override managed accessibility attributes.
Attribute names are lowercased before they are checked. Inline handlers
(`on*`, `hx-on*`, `x-on*`, `x-init`), Alpine shorthands (`@click`, `:class`) and
the managed `aria-invalid` and `aria-describedby` attributes raise a
`TemplateSyntaxError`: when the template compiles for named arguments, and when
the field renders for `widget_attrs`. The same names in a form's `daisy_fields`
raise `ImproperlyConfigured`.

<p align="center">
  <img alt="The daisy_field tag renders an input with input-sm and hx attributes, then a field with onclick fails with TemplateSyntaxError: Attribute is not allowed: onclick" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/field.gif" width="880">
</p>

The Cotton integration keeps widget attributes separate from responsive wrapper
layout. This preview shows the same field component at mobile and desktop widths:

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/widget-attrs-dark-mobile.png">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/widget-attrs-dark-desktop.png">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/widget-attrs-light-mobile.png">
  <img alt="Responsive Django field adapter example: HTMX and data attributes plus input-sm are rendered on the email input, while the field wrapper spans two columns on desktop" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/widget-attrs-light-desktop.png" width="880">
</picture>

Regenerate these screenshots after changing the preview with `just demo-images`.

### Layouts and addons

Fields stay stacked by default. Set
`FORM_RENDERER = "daisy_forms.renderers.DaisyHorizontalFormRenderer"` (or a
form's `default_renderer`) to put every label beside its control, or opt single
fields into a horizontal layout, inline choices, or text addons:

```django
{% load daisy_forms %}
{% daisy_field form.email template="daisy_forms/field_horizontal.html" %}
{% daisy_field form.plan choices="inline" %}
{% daisy_field form.features choices="inline" %}
{% daisy_field form.price prefix="$" suffix="USD" %}
```

<p align="center">
  <img alt="Before and after: default stacked form fields compared with horizontal labels, inline choices, and price addons" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/images/forms-before-after.png" width="880">
</p>

<p align="center">
  <img alt="Setting DaisyHorizontalFormRenderer re-renders the same signup form with labels beside their controls, inline plan choices, and a dollar-USD budget addon" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/layouts.gif" width="880">
</p>

- **Horizontal fields.** `field_horizontal.html` stacks the label and control on
  narrow screens and places them side by side from the `md` breakpoint.
- **Inline choices.** `choices="inline"` lays out stock `RadioSelect` and
  `CheckboxSelectMultiple` options in a wrapping row.
- **Text addons.** `prefix` and `suffix` join plain text to stock single-line
  widgets styled with daisyUI's `input` component. Values are escaped, so pass
  `$` or `kg` rather than HTML. Addons copy the input's size, color, and error
  modifiers, so `class+="input-sm"` or a validation error styles the whole
  group.

Unsupported combinations, such as `choices="grid"`, `choices` on a select, or
`prefix` on a hidden, checkbox, or radio field, raise a `TemplateSyntaxError`
when the field renders. The layout classes are part of the `daisy_forms_css`
output, so regenerate that file when upgrading the package.

### Fieldsets

Group `{{ form }}` output into sections with an admin-style `fieldsets`
attribute, and apply `{% daisy_field %}` options from the form with
`daisy_fields`:

```python
class SignupForm(forms.Form):
    fieldsets = (
        ("Account", {"fields": ("email", ("first_name", "last_name"))}),
        ("Preferences", {"fields": ("plan",), "classes": ("collapse",)}),
    )
    daisy_fields = {"plan": {"choices": "inline"}}
```

A tuple renders a responsive row, and `collapse` renders a `<details>` section
that needs no JavaScript and opens when one of its fields has an error.

<p align="center">
  <img alt="A fieldsets declaration renders Account, Workspace, and a collapsed Advanced section, which opens on click" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/fieldsets.gif" width="880">
</p>

### Formsets

`{{ formset }}` works as is. For rows that people add and remove, include one of
the opt-in templates and load the dependency-free script:

```django
{% load static %}
{% include "daisy_forms/formset_table.html" with formset=formset %}
<script src="{% static 'daisy_forms/js/formset.js' %}" defer></script>
```

`formset_table.html` renders one table row per form; `formset_dynamic.html`
renders each form in a card. **Add another** clones `empty_form`, **Remove**
deletes unsaved rows and marks saved rows for deletion with **Undo remove**, and
the buttons respect `min_num` and `max_num`. Without JavaScript the `DELETE`
checkbox stays visible and the formset submits as usual. Formsets that htmx
swaps in are initialised too. See the
[formsets guide](https://difegam.github.io/django-daisy-forms/guide/formsets/).

<p align="center">
  <img alt="A table formset with formset.js: Add another appends a third row, and Remove on a saved row dims it and offers Undo remove" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/formsets.gif" width="880">
</p>

### Composed forms

For full control, use ordinary Django template markup to group fields and
place actions:

```django
{% load daisy_forms %}
<form method="post">
  {% csrf_token %}
  <fieldset>
    <legend>Account</legend>
    {% daisy_field form.email template="daisy_forms/field_horizontal.html" label_class="font-semibold" %}
  </fieldset>
  <fieldset>
    <legend>Plan and features</legend>
    {% daisy_field form.plan choices="inline" %}
    {% daisy_field form.features choices="inline" %}
  </fieldset>
  <div class="flex flex-col gap-3 sm:flex-row sm:justify-end">
    <button class="btn btn-ghost" type="reset">Reset</button>
    <button class="btn btn-primary" type="submit">Save</button>
  </div>
</form>
```

### Tailwind CSS

The package requires Tailwind CSS 4.1 or later and daisyUI 5.0.36 or later.
Tailwind does not scan `site-packages`, so the package ships its classes as a
source file. Generate it in the project that owns the Tailwind build:

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
```

Import the generated file after Tailwind and daisyUI:

```css
@import "tailwindcss";
@plugin "daisyui";
@import "./daisy-forms.css";
```

Then check it in CI:

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css --check
```

<p align="center">
  <img alt="daisy_forms_css writes an @source inline file listing every class the package emits, and the --check run exits cleanly" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/css.gif" width="880">
</p>

### Themes

The markup uses daisyUI component classes only, so any daisyUI theme applies
through `data-theme` with nothing to configure in the package.

<p align="center">
  <img alt="The same signup form switching between the dark, cupcake, synthwave, nord, and retro daisyUI themes" src="https://raw.githubusercontent.com/difegam/django-daisy-forms/main/docs/assets/demo/themes.gif" width="520">
</p>

## Support

| Requirement | Supported |
| --- | --- |
| Python | 3.12 or later |
| Django | 5.2, 6.0, 6.1 |
| Tailwind CSS | 4.1 or later |
| daisyUI | 5.0.36 or later |

The package has one runtime dependency, Django. Tailwind CSS and daisyUI remain
dependencies of the project that consumes this package.

## Development

Install [uv](https://docs.astral.sh/uv/) and [Just](https://just.systems/), then
run:

```bash
just init    # install every dependency group and the Git hooks
just check   # format check, lint, strict type check, and tests
just         # list every recipe with its description
```

Run `just verify` before opening a pull request to run the same checks as CI.
The [development guide](https://difegam.github.io/django-daisy-forms/development/)
covers testing, browser checks, Git hooks, CI, documentation, the agent skill,
and the release process.

## License

MIT. See [LICENSE](https://github.com/difegam/django-daisy-forms/blob/main/LICENSE).
