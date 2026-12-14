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

Then render `{{ form }}` as usual. `python manage.py check --tag templates` reports
`daisy_forms.E001` when `django.forms` is missing from `INSTALLED_APPS`, and
`daisy_forms.W001` when `FORM_RENDERER` is not the daisy renderer.

Tailwind CSS 4.1+ and daisyUI must see the package's classes. Generate the
source file once, then import it from your stylesheet:

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
```

Read the [full documentation](https://difegam.github.io/django-daisy-forms/) for guides on rendering, validation,
per-field control, layouts, formsets, Tailwind CSS, themes, and Django Cotton,
plus the API reference and troubleshooting.

## Why django-daisy-forms

- **One setting.** `FORM_RENDERER` switches every `{{ form }}`, `{{ formset }}`
  and `{{ form.field.as_field_group }}` to daisyUI markup. No FormHelper and
  no layout DSL.
- **Built on Django's APIs.** A class registry gives each widget its daisyUI
  component through a custom `BoundField`.
- **The server has the final say.** Errors come from Django validation and use
  the `aria-invalid` and `aria-describedby` ids Django already generates.
- **One tag for per-field control.** `{% daisy_field %}` merges classes,
  forwards `hx-*` attributes, and opts fields into layouts and addons.
- **CSS that can't drift.** A management command writes the Tailwind source
  file, and `--check` fails CI when it is out of date.
- **Small footprint.** One runtime dependency, Django.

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

Each feature has a guide in the [documentation](https://difegam.github.io/django-daisy-forms/):

- [Rendering](https://difegam.github.io/django-daisy-forms/guide/rendering/): every Django widget gets its daisyUI component class.
- [Validation](https://difegam.github.io/django-daisy-forms/guide/validation/): accessible, server-side errors.
- [Per-field control](https://difegam.github.io/django-daisy-forms/guide/per-field-control/): the `{% daisy_field %}` tag.
- [Layouts and addons](https://difegam.github.io/django-daisy-forms/guide/layouts-addons/): horizontal fields, inline choices, text addons, and fieldsets.
- [Formsets](https://difegam.github.io/django-daisy-forms/guide/formsets/): table and dynamic rows.
- [Django Cotton](https://difegam.github.io/django-daisy-forms/guide/cotton/): app-owned field components.
- [Tailwind CSS](https://difegam.github.io/django-daisy-forms/guide/tailwind-css/): generate and check the source file.
- [Themes](https://difegam.github.io/django-daisy-forms/guide/themes/): any daisyUI theme works through `data-theme`.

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
