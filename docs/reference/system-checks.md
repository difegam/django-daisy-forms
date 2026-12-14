# System checks

Two system checks catch the two setup mistakes that leave forms unstyled. They run with `manage.py check` and at server start.

| ID                 | Level   | Meaning                                                                          |
| ------------------ | ------- | -------------------------------------------------------------------------------- |
| `daisy_forms.E001` | Error   | `django.forms` is missing from `INSTALLED_APPS`.                                 |
| `daisy_forms.W001` | Warning | `FORM_RENDERER` is not `DaisyFormRenderer` or a subclass, or cannot be imported. |

## Run the checks

The checks carry Django's `templates` tag, so select them with that tag:

```bash
python manage.py check --tag templates
```

A correct setup prints:

```text
System check identified no issues (0 silenced).
```

!!! warning "There is no `daisy_forms` tag"

    `manage.py check --tag daisy_forms` fails with `There is no system check with the "daisy_forms" tag.` Use `--tag templates`, or run plain `python manage.py check`.

## daisy_forms.E001

Message: `"django.forms" must be in INSTALLED_APPS for DaisyFormRenderer.`

`DaisyFormRenderer` extends Django's `TemplatesSetting`, which needs `django.forms` installed. Add it before `daisy_forms`:

```python
INSTALLED_APPS = [
    # ...
    "django.forms",
    "daisy_forms",
]
```

## daisy_forms.W001

Two messages share this ID:

- `FORM_RENDERER '<path>' could not be imported: <error>`: the dotted path is misspelled or the module is missing.
- `FORM_RENDERER is not DaisyFormRenderer or a subclass of it.`: the setting points at another renderer, such as Django's default.

Set it in your settings:

```python
FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
```

`DaisyHorizontalFormRenderer` is a subclass and passes the check. Without the setting, forms render as plain Django markup. Ignore the warning only when you deliberately use a different renderer for specific forms (for example through a form's `default_renderer`) or are testing without the renderer.

To silence it:

```python
SILENCED_SYSTEM_CHECKS = ["daisy_forms.W001"]
```

## Implementation

The checks live in `daisy_forms/checks.py` and register when the app's `ready()` runs:

```python
--8<-- "src/daisy_forms/checks.py"
```

Next: [Troubleshooting](../guide/troubleshooting.md).
