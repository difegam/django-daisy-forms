# Management commands

The package provides one management command, `daisy_forms_css`. It writes the Tailwind source file that makes your build keep the package's classes.

## daisy_forms_css

Generates a CSS file with an `@source inline()` directive listing every daisyUI class the package uses.

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
```

This creates a file with an inline source listing all package classes.

Options:

| Option                | Effect                                                                                                                                                            |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--output PATH`       | Output file. Defaults to `daisy-forms.css` in the current directory. Missing parent directories are created.                                                      |
| `--check`             | Compare the file with what would be generated. Writes nothing. A missing or different file raises `CommandError: <path> is out of date.` and exits with status 1. |
| `--print-source-path` | Print `@source "<path to the package templates>";` and exit. Writes no file. For local development only.                                                          |

The command takes `all_classes()` from `daisy_forms.classes`, sorts the names, and writes one `@source inline()` directive under a version comment. Run it after installation, after every upgrade, and in CI with `--check`.

!!! note

    Like any management command, it runs Django's system checks first. Fix reported errors, or pass `--skip-checks`.

### Committing the file

Commit the generated file to your repository. This ensures that:

- All developers use the same classes
- CI can verify the file is up to date
- Deployment doesn't require running the command

### Example workflow

1. Install the package:

    ```bash
    uv add django-daisy-forms
    ```

2. Generate the CSS source file:

    ```bash
    python manage.py daisy_forms_css --output static/src/daisy-forms.css
    ```

3. Import it in your main CSS file:

    ```css
    @import "tailwindcss";
    @plugin "daisyui";
    @import "./daisy-forms.css";
    ```

4. Commit the generated file:

    ```bash
    git add static/src/daisy-forms.css
    git commit -m "Add daisy-forms CSS source file"
    ```

5. Add a CI check:

    ```yaml
    - name: Check daisy-forms CSS
      run: python manage.py daisy_forms_css --output static/src/daisy-forms.css --check
    ```

Next: [Tailwind CSS integration](../guide/tailwind-css.md) or [System checks](system-checks.md).
