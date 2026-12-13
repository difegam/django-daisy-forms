"""Attribute-name rules shared by every way of setting field attributes."""

from collections.abc import Callable

import pytest
from django import forms
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template, TemplateSyntaxError
from django.test import override_settings


class EmailForm(forms.Form):
    email = forms.EmailField()


def render_tag_argument(name: str, value: str) -> str:
    """Set the attribute as a ``{% daisy_field name=value %}`` argument."""

    return Template(
        f'{{% load daisy_forms %}}{{% daisy_field form.email {name}="{value}" %}}'
    ).render(Context({"form": EmailForm()}))


def render_widget_attrs(name: str, value: str) -> str:
    """Set the attribute through a ``widget_attrs`` mapping."""

    return Template(
        "{% load daisy_forms %}{% daisy_field form.email widget_attrs=attrs %}"
    ).render(Context({"form": EmailForm(), "attrs": {name: value}}))


def render_daisy_fields(name: str, value: str) -> str:
    """Declare the attribute in the form's ``daisy_fields``."""

    form = EmailForm()
    setattr(form, "daisy_fields", {"email": {name: value}})  # noqa: B010
    return Template("{{ form }}").render(Context({"form": form}))


Render = Callable[[str, str], str]
ENTRY_POINTS: list[tuple[Render, type[Exception]]] = [
    (render_tag_argument, TemplateSyntaxError),
    (render_widget_attrs, TemplateSyntaxError),
    (render_daisy_fields, ImproperlyConfigured),
]
ENTRY_POINT_IDS = ["tag-argument", "widget-attrs", "daisy-fields"]


@pytest.mark.parametrize(
    "name",
    ["OnClick", "X-On:click", "Hx-On:click", "X-Init", "Aria-Invalid", "@click"],
)
@pytest.mark.parametrize(("render", "error"), ENTRY_POINTS, ids=ENTRY_POINT_IDS)
@override_settings(FORM_RENDERER="daisy_forms.renderers.DaisyFormRenderer")
def test_unsafe_names_are_rejected_in_any_case(
    render: Render, error: type[Exception], name: str
) -> None:
    with pytest.raises(error):
        render(name, "x")


@pytest.mark.parametrize(
    ("render", "error", "name", "message"),
    [
        (
            render_widget_attrs,
            TemplateSyntaxError,
            "Label",
            "cannot set field option: Label",
        ),
        (
            render_widget_attrs,
            TemplateSyntaxError,
            "WIDGET_ATTRS",
            "widget_attrs is only supported",
        ),
        (
            render_daisy_fields,
            ImproperlyConfigured,
            "WIDGET_ATTRS",
            "widget_attrs is only supported",
        ),
    ],
    ids=["mapping-label", "mapping-widget-attrs", "daisy-fields-widget-attrs"],
)
@override_settings(FORM_RENDERER="daisy_forms.renderers.DaisyFormRenderer")
def test_option_names_are_reserved_outside_the_tag(
    render: Render, error: type[Exception], name: str, message: str
) -> None:
    with pytest.raises(error, match=message):
        render(name, "x")


@pytest.mark.parametrize(
    "render", [render_tag_argument, render_daisy_fields], ids=["tag", "daisy-fields"]
)
@override_settings(FORM_RENDERER="daisy_forms.renderers.DaisyFormRenderer")
def test_mixed_case_option_names_set_the_option(render: Render) -> None:
    output = render("Label", "Work email")

    assert "Work email" in output
    assert 'Label="' not in output
    assert ' label="' not in output


@pytest.mark.parametrize(
    "render",
    [render_tag_argument, render_widget_attrs, render_daisy_fields],
    ids=ENTRY_POINT_IDS,
)
@override_settings(FORM_RENDERER="daisy_forms.renderers.DaisyFormRenderer")
def test_mixed_case_class_merges_into_class(render: Render) -> None:
    output = render("Class", "input-sm")

    assert 'class="input input-sm w-full"' in output
    assert "Class=" not in output


@pytest.mark.parametrize(
    ("name", "hint"),
    [("required", "field.required"), ("disabled", "field.disabled")],
)
@override_settings(FORM_RENDERER="daisy_forms.renderers.DaisyFormRenderer")
def test_widget_attrs_rejects_false_for_attributes_django_sets(
    name: str, hint: str
) -> None:
    template = Template(
        "{% load daisy_forms %}{% daisy_field form.email widget_attrs=attrs %}"
    )

    with pytest.raises(TemplateSyntaxError, match=hint):
        template.render(Context({"form": EmailForm(), "attrs": {name: False}}))


@override_settings(FORM_RENDERER="daisy_forms.renderers.DaisyFormRenderer")
def test_rendering_does_not_mutate_inputs() -> None:
    form = EmailForm()
    declared = {"email": {"class": "input-sm", "hx-post": "/validate/"}}
    setattr(form, "daisy_fields", declared)  # noqa: B010
    widget_attrs = {"Class": "input-primary", "hx-trigger": "blur", "title": None}
    expected_declared = {"email": dict(declared["email"])}
    expected_widget_attrs = dict(widget_attrs)
    expected_widget = dict(form.fields["email"].widget.attrs)

    Template(
        "{% load daisy_forms %}{% daisy_field form.email widget_attrs=attrs %}"
        "{% daisy_field form.email widget_attrs=attrs %}"
    ).render(Context({"form": form, "attrs": widget_attrs}))

    assert declared == expected_declared
    assert widget_attrs == expected_widget_attrs
    assert form.fields["email"].widget.attrs == expected_widget
