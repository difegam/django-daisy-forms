# Migrating from django-crispy-forms

django-daisy-forms renders daisyUI 5 markup through Django's own form renderer. If you use crispy-forms with a Tailwind or daisyUI template pack, you can replace it one template at a time.

The two packages have different models:

| crispy-forms                                | django-daisy-forms                                                  |
| ------------------------------------------- | ------------------------------------------------------------------- |
| `{{ form\|crispy }}` or `{% crispy form %}` | `{{ form }}`                                                        |
| `CRISPY_TEMPLATE_PACK` setting              | `FORM_RENDERER` setting                                             |
| `FormHelper` and `Layout` on the form       | `fieldsets` and `daisy_fields` attributes on the form               |
| `{{ field\|as_crispy_field }}`              | `{{ form.field.as_field_group }}` or `{% daisy_field form.field %}` |
| `Field("name", css_class="...")`            | `daisy_fields = {"name": {"class": "..."}}`                         |
| `Div`, `Row`, `Column`                      | A tuple of field names in `fieldsets`                               |
| `PrependedText`, `AppendedText`             | `prefix=` and `suffix=`                                             |
| `InlineRadios`                              | `choices="inline"`                                                  |

## Step 1. Install and configure

Keep crispy-forms installed while you migrate. Add the package and the renderer:

=== "uv"

    ```bash
    uv add django-daisy-forms
    ```

=== "pip"

    ```bash
    python -m pip install django-daisy-forms
    ```

```python
# settings.py

INSTALLED_APPS = [
    # ...
    "django.forms",
    "daisy_forms",
]

FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"
```

Run `python manage.py check --tag templates`. Then generate the Tailwind source file so the daisyUI classes are in your CSS. See [Tailwind CSS](../guide/tailwind-css.md).

!!! warning

    `FORM_RENDERER` is a project-wide setting. Every form that Django renders itself switches to daisyUI markup at once. Forms that you still render with `|crispy` or `{% crispy %}` use crispy's templates, but their widgets can also pick up daisyUI classes, so check them in a browser and migrate them soon.

## Step 2. Replace the filter or tag

Change each crispy call to `{{ form }}`.

=== "Before"

    ```django
    {% load crispy_forms_tags %}
    <form method="post">
      {% csrf_token %}
      {{ form|crispy }}
      <button class="btn btn-primary" type="submit">Save</button>
    </form>
    ```

=== "After"

    ```django
    <form method="post">
      {% csrf_token %}
      {{ form }}
      <button class="btn btn-primary" type="submit">Save</button>
    </form>
    ```

`{{ form }}` renders every field, the non-field error alert, and hidden fields. You still write the `<form>` element, `{% csrf_token %}`, and the buttons.

If a template used `{% crispy form %}` with a `FormHelper`, the helper rendered the `<form>` tag for you. Add the tag back by hand.

## Step 3. Convert `FormHelper` and `Layout`

Move layout from a helper object to attributes on the form.

=== "Before"

    ```python
    from crispy_forms.helper import FormHelper
    from crispy_forms.layout import Layout, Fieldset, Row, Column


    class SignupForm(forms.Form):
        email = forms.EmailField()
        first_name = forms.CharField()
        last_name = forms.CharField()

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.helper = FormHelper()
            self.helper.layout = Layout(
                Fieldset(
                    "Account",
                    "email",
                    Row(Column("first_name"), Column("last_name")),
                ),
            )
    ```

=== "After"

    ```python
    class SignupForm(forms.Form):
        email = forms.EmailField()
        first_name = forms.CharField()
        last_name = forms.CharField()

        fieldsets = (
            ("Account", {"fields": ("email", ("first_name", "last_name"))}),
        )
    ```

Each entry in `fieldsets` is a title and a dict with `fields`, and optionally `description` and `classes`. A tuple inside `fields` is a row of up to four fields. `"collapse"` in `classes` makes a collapsible section. See [Layouts & addons](../guide/layouts-addons.md#fieldsets).

Per-field options move to `daisy_fields`:

=== "Before"

    ```python
    from crispy_forms.bootstrap import PrependedText

    self.helper.layout = Layout(
        PrependedText("price", "$"),
        InlineRadios("plan"),
    )
    ```

=== "After"

    ```python
    daisy_fields = {
        "price": {"prefix": "$"},
        "plan": {"choices": "inline"},
    }
    ```

For one-off changes in a template, use `{% daisy_field form.price prefix="$" %}`. See [Per-field control](../guide/per-field-control.md).

Horizontal forms use `DaisyHorizontalFormRenderer` in place of crispy's `helper.form_class = "form-horizontal"`. See [Layouts & addons](../guide/layouts-addons.md#horizontal-fields).

## Step 4. Remove leftovers

When no template uses crispy any more:

1. Delete `{% load crispy_forms_tags %}` and `{% load crispy_forms_filters %}` lines.

2. Remove `FormHelper` imports and `self.helper` assignments from forms.

3. Remove `"crispy_forms"` and the template pack app, such as `"crispy_tailwind"`, from `INSTALLED_APPS`.

4. Delete `CRISPY_ALLOWED_TEMPLATE_PACKS` and `CRISPY_TEMPLATE_PACK` from settings.

5. Uninstall the packages:

    === "uv"

        ```bash
        uv remove django-crispy-forms crispy-tailwind
        ```

    === "pip"

        ```bash
        python -m pip uninstall django-crispy-forms crispy-tailwind
        ```

6. Search for stragglers: `grep -rn "crispy" --include="*.py" --include="*.html" .`

Run `python manage.py check` and your test suite. Then open each migrated form in a browser, including an invalid submission, to see the error markup.

## What changes in the HTML

- Errors render as a `ul.text-error` under the label and the control gets an `-error` class and `aria-invalid="true"`. See [Validation & errors](../guide/validation.md).
- Required fields get a `*` marker after the label.
- Crispy's wrapper `div` classes (`form-group`, `mb-3`) are gone. Fields are `div.fieldset` or `fieldset.fieldset`.
- Custom `css_class` values move to `class+=` in the tag or `"class"` in `daisy_fields`, and Tailwind must scan the files that contain them.

## FAQ

### Can I use both packages in one project?

Yes. They do not share state. Forms rendered with `|crispy` or `{% crispy %}` use crispy's templates, and forms rendered with `{{ form }}` use `FORM_RENDERER`. Migrate by template.

### Is there a drop-in `|crispy` replacement?

No. `{{ form }}` is the replacement. There is no `crispy_forms` template pack or compatibility layer.

### Do I need `FormHelper` for anything?

No. Layout comes from `fieldsets`, per-field options from `daisy_fields`, and form tag attributes are plain HTML in your template.

### What replaces `helper.form_tag = False`?

Nothing is needed. `{{ form }}` never renders a `<form>` tag.

### Where do `Submit` buttons go?

In your template, as daisyUI `btn` elements. The package does not render buttons.

### Can I keep Bootstrap or plain Tailwind forms?

Not with this package. It emits daisyUI 5 classes only. See [Why django-daisy-forms](why.md).

### Does it support crispy's other layout objects, such as `HTML`, `Div` or `TabHolder`?

No. Put extra markup in the template around `{{ form }}`, or render fields one at a time with `{% daisy_field %}`. See [Composed forms](../guide/layouts-addons.md#composed-forms).

Next: [Per-field control](../guide/per-field-control.md).
