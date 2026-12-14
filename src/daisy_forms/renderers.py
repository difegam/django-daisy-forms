"""Django form renderer configuration."""

from django.forms.renderers import TemplatesSetting

from .boundfield import DaisyBoundField


class DaisyFormRenderer(TemplatesSetting):
    """Render forms, formsets, and fields with the stacked daisyUI templates."""

    form_template_name = "daisy_forms/form.html"
    formset_template_name = "daisy_forms/formset.html"
    field_template_name = "daisy_forms/field.html"
    bound_field_class = DaisyBoundField


class DaisyHorizontalFormRenderer(DaisyFormRenderer):
    """Render fields with the label beside the control instead of above it."""

    field_template_name = "daisy_forms/field_horizontal.html"
