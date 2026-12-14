# Guide

The guide explains how django-daisy-forms renders forms and how to change that output. Each page opens with the problem it solves, shows a minimal example, and ends with a link to the next page.

New to the package? Start with [Getting started](../getting-started/index.md), then read [Fundamentals](fundamentals.md) to build the example form that later pages reuse.

## Choose a page

| You want to...                                        | Read                                            |
| ----------------------------------------------------- | ----------------------------------------------- |
| See which daisyUI class each widget gets              | [Rendering forms](rendering.md)                 |
| Show errors, help text, and htmx validation           | [Validation & errors](validation.md)            |
| Change one field without touching the form class      | [Per-field control](per-field-control.md)       |
| Forward attributes from a Cotton component            | [Django Cotton](cotton.md)                      |
| Lay out horizontal fields, fieldsets, inline choices  | [Layouts & addons](layouts-addons.md)           |
| Let people add and remove formset rows                | [Formsets](formsets.md)                         |
| Get the package classes into your Tailwind build      | [Tailwind CSS integration](tailwind-css.md)     |
| Switch daisyUI themes                                 | [Themes](themes.md)                             |
| Fix a problem                                         | [Troubleshooting](troubleshooting.md)           |

## Two ways to configure a field

Every field option works in two places. Pick the one that matches how widely it applies.

| Where                               | Use it for                                                         | Example                                          |
| ----------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------ |
| `daisy_fields` or `fieldsets` on the form | Defaults that `{{ form }}` and every template should honor   | `daisy_fields = {"price": {"prefix": "$"}}`      |
| `{% daisy_field %}` in a template   | A one-off change on a single page                                  | `{% daisy_field form.price class+="input-sm" %}` |

The two layer: options from the tag are added on top of the form's `daisy_fields`. See [Per-field control](per-field-control.md).

Next: [Rendering forms](rendering.md).
