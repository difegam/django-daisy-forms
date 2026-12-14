# Tutorial

This tutorial builds one `SignupForm` in five short steps. Each step adds one feature and shows the HTML it renders.

| Step                                                       | You add                                         |
| ---------------------------------------------------------- | ----------------------------------------------- |
| [1. Basics](01-basics.md)                                  | The renderer, so `{{ form }}` uses daisyUI.     |
| [2. Per-field control](02-per-field-control.md)            | `{% daisy_field %}` and `daisy_fields`.         |
| [3. Fieldsets and rows](03-fieldsets-and-rows.md)          | Sections, side-by-side fields, a collapse.      |
| [4. Horizontal layout and addons](04-horizontal-addons.md) | Labels beside controls, text addons.            |
| [5. Formsets with JavaScript](05-formsets.md)              | Add and remove rows for a teammates list.       |

## Before you start

You need a Django project with django-daisy-forms installed and your Tailwind build set up. If you have not done that yet, follow [Getting started](../getting-started/index.md).

The HTML shown in each step comes from rendering the code with the package's own test settings, so it matches what you get.

Two ideas come up throughout: some options apply to the whole form (the renderer, `fieldsets`, `daisy_fields`) and some to one field in a template (`{% daisy_field %}`). [Fundamentals](../guide/fundamentals.md) explains the difference. You can read it first or return to it later.

Next: [1. Basics](01-basics.md)
