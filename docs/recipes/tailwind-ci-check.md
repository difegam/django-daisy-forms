# Tailwind CSS check in CI

## Problem

Tailwind does not scan `site-packages`, so daisyUI classes that the package emits are missing from your CSS unless you commit a generated source file. After an upgrade that file can go stale and forms lose styles in production only.

## Code

Generate and commit the file once:

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
```

Import it after Tailwind and daisyUI:

```css
@import "tailwindcss";
@plugin "daisyui";
@import "./daisy-forms.css";
```

Then fail CI when the committed file differs from the one the installed version would generate. `--check` writes nothing and raises `CommandError` (exit status 1) when the file is missing or out of date.

=== "GitHub Actions"

    ```yaml
    - name: Check daisy-forms CSS
      run: python manage.py daisy_forms_css --output static/src/daisy-forms.css --check
    ```

=== "uv"

    ```yaml
    - name: Check daisy-forms CSS
      run: uv run python manage.py daisy_forms_css --output static/src/daisy-forms.css --check
    ```

=== "just"

    ```just
    css-check:
        uv run python manage.py daisy_forms_css --output static/src/daisy-forms.css --check
    ```

## Result

An up-to-date file exits with status 0 and prints nothing. After you upgrade the package without regenerating, the check fails:

```text
CommandError: static/src/daisy-forms.css is out of date.
```

Fix it by regenerating and committing:

```bash
python manage.py daisy_forms_css --output static/src/daisy-forms.css
git add static/src/daisy-forms.css
```

## Edge cases

- The check compares the whole file, including the version header, so upgrading the package changes it even when no classes changed.

- Run the check in an environment where your settings import cleanly. In a test project you can pass `--settings` and `--skip-checks`.

- The check proves the source file is current. It does not prove Tailwind compiled the classes. Search your built CSS for a probe class that the package emits and your own templates do not, such as `input-error`:

    ```bash
    grep -c "\.input-error" static/css/main.css
    ```

See [Tailwind CSS](../guide/tailwind-css.md) and [Management commands](../reference/management-commands.md).
