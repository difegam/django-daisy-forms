"""Bound-field behavior for daisyUI controls."""

from __future__ import annotations

import copy
import re
from collections.abc import Iterable, Mapping
from types import MappingProxyType
from typing import Any, Final, cast

from django.core.exceptions import ImproperlyConfigured
from django.forms.boundfield import BoundField
from django.forms.fields import Field
from django.forms.forms import BaseForm
from django.forms.widgets import CheckboxSelectMultiple, Input, RadioSelect, Widget
from django.template import TemplateDoesNotExist, TemplateSyntaxError
from django.utils.html import format_html
from django.utils.safestring import SafeString

from .classes import WIDGET_CLASSES, daisy_class_for

_SIZED_CLASSES: Final = frozenset({"input", "textarea", "select", "file-input"})
_NON_TEXT_INPUT_TYPES: Final = frozenset(
    {"button", "checkbox", "file", "hidden", "image", "radio", "reset", "submit"}
)
# daisyUI input modifiers that text addons mirror so the joined group matches
_ADDON_MODIFIER_RE: Final = re.compile(
    r"^input-(?:xs|sm|md|lg|xl|neutral|primary|secondary|accent|info|success"
    r"|warning|error|ghost)$"
)

# stock widget template -> (stock option, daisy template, daisy option)
_DAISY_TEMPLATES: Final[Mapping[str, tuple[str | None, str, str | None]]] = {
    "django/forms/widgets/radio.html": (
        "django/forms/widgets/radio_option.html",
        "daisy_forms/widgets/radio.html",
        "daisy_forms/widgets/radio_option.html",
    ),
    "django/forms/widgets/checkbox_select.html": (
        "django/forms/widgets/checkbox_option.html",
        "daisy_forms/widgets/checkbox_select.html",
        "daisy_forms/widgets/checkbox_option.html",
    ),
    "django/forms/widgets/clearable_file_input.html": (
        None,
        "daisy_forms/widgets/clearable_file_input.html",
        None,
    ),
}

_INLINE_DAISY_TEMPLATES: Final[Mapping[str, str]] = {
    "daisy_forms/widgets/radio.html": "daisy_forms/widgets/radio_inline.html",
    "daisy_forms/widgets/checkbox_select.html": (
        "daisy_forms/widgets/checkbox_select_inline.html"
    ),
}


_RESERVED_ATTRIBUTES: Final = frozenset({"aria-invalid", "aria-describedby"})
_ATTRIBUTE_NAME_RE: Final = re.compile(r"^[A-Za-z_][A-Za-z0-9_:.-]*$")
_INLINE_HANDLER_RE: Final = re.compile(r"^(?:data-)?(?:on|hx-on|x-on|x-init)")
# Django's BoundField.build_widget_attrs re-adds these for required or disabled
# fields after merging caller attrs, so False cannot remove them.
_FORCED_BY_DJANGO: Final[Mapping[str, str]] = MappingProxyType(
    {
        "required": "set field.required or form.use_required_attribute instead",
        "disabled": "set field.disabled instead",
    }
)

# field option -> DaisyBoundField attribute it sets
_FIELD_OPTION_ATTRIBUTES: Final[Mapping[str, str]] = MappingProxyType(
    {
        "label": "label",
        "label_class": "label_class",
        "wrapper_class": "wrapper_class",
        "template": "template_override",
        "choices": "choice_layout",
        "prefix": "prefix",
        "suffix": "suffix",
    }
)
FIELD_OPTIONS: Final = frozenset(_FIELD_OPTION_ATTRIBUTES)
TAG_OPTIONS: Final = FIELD_OPTIONS | {"widget_attrs"}


class InvalidAttributeError(ValueError):
    """A field option or widget attribute that daisy_forms refuses to set."""


def merge_class(existing: str | None, extra: str) -> str:
    """Join two class strings, skipping empty parts."""
    return " ".join(part for part in (existing, extra) if part)


def option_text(value: object) -> str:
    """Return ``value`` as text, with ``None`` as an empty string."""
    return "" if value is None else str(value)


def _str_or_none(value: str | bool | None) -> str | None:
    return value if isinstance(value, str) else None


def clean_attribute_name(name: object, *, options: frozenset[str]) -> str:
    """Return ``name`` lowercased, or raise ``InvalidAttributeError``.

    HTML lowercases attribute names when parsing, so names are compared and
    rendered lowercased. The name must be a plain attribute name (letters,
    digits, ``_ : . -``, not starting with a digit or punctuation), must not be
    an inline event handler such as ``onclick``, ``hx-on:*`` or ``x-on:*``, and
    must not be an accessibility attribute the field manages itself. Names in
    ``TAG_OPTIONS`` are accepted only when listed in ``options``.
    """

    if not isinstance(name, str) or not _ATTRIBUTE_NAME_RE.fullmatch(name):
        raise InvalidAttributeError(f"Attribute is not allowed: {name}")
    lowered = name.lower()
    if _INLINE_HANDLER_RE.match(lowered) or lowered in _RESERVED_ATTRIBUTES:
        raise InvalidAttributeError(f"Attribute is not allowed: {name}")
    if lowered in TAG_OPTIONS and lowered not in options:
        if lowered == "widget_attrs":
            raise InvalidAttributeError(
                "widget_attrs is only supported as a {% daisy_field %} argument; "
                "declare attributes as flat keys."
            )
        raise InvalidAttributeError(f"cannot set field option: {name}")
    return lowered


def clean_widget_attrs(value: object) -> list[tuple[str, str | bool]]:
    """Validate a ``widget_attrs`` mapping and return it as field options.

    ``None`` values are skipped and numbers are rendered as strings. ``False``
    omits an attribute, except ``required`` and ``disabled``, which Django sets
    from the field and which are therefore rejected. ``class`` must be a string
    and merges with the field's classes.
    """

    if not isinstance(value, Mapping):
        raise InvalidAttributeError("widget_attrs must resolve to a mapping.")
    options: list[tuple[str, str | bool]] = []
    for name, attr_value in value.items():
        option_name = clean_attribute_name(name, options=frozenset())
        if attr_value is None:
            continue
        if attr_value is False and option_name in _FORCED_BY_DJANGO:
            raise InvalidAttributeError(
                f"{option_name}=False has no effect because Django sets it from "
                f"the field; {_FORCED_BY_DJANGO[option_name]}."
            )
        if option_name == "class" and not isinstance(attr_value, str):
            raise InvalidAttributeError("class must be a string.")
        if isinstance(attr_value, (str, bool)):
            options.append((option_name, attr_value))
        elif isinstance(attr_value, (int, float)):
            options.append((option_name, str(attr_value)))
        else:
            raise InvalidAttributeError(
                f"widget_attrs values must be strings, numbers, or booleans: {name}"
            )
    return options


def _declared_field_options(form: BaseForm, name: str) -> Mapping[str, object]:
    """Return the validated ``daisy_fields`` options a form declares for a field."""

    declared = getattr(form, "daisy_fields", None)
    if not declared:
        return {}
    form_name = type(form).__name__
    if not isinstance(declared, Mapping):
        raise ImproperlyConfigured(f"{form_name}.daisy_fields must be a mapping.")
    unknown = [key for key in declared if key not in form.fields]
    if unknown:
        raise ImproperlyConfigured(
            f"{form_name}.daisy_fields names unknown fields: {', '.join(unknown)}."
        )
    options = declared.get(name) or {}
    if not isinstance(options, Mapping):
        raise ImproperlyConfigured(
            f"{form_name}.daisy_fields[{name!r}] must be a mapping."
        )
    cleaned: dict[str, object] = {}
    for option, value in options.items():
        try:
            cleaned[clean_attribute_name(option, options=FIELD_OPTIONS)] = value
        except InvalidAttributeError as error:
            raise ImproperlyConfigured(
                f"{form_name}.daisy_fields[{name!r}]: {error}"
            ) from error
    return cleaned


def _uses_registered_stock_template(widget: Widget) -> bool:
    """Return whether a registered widget still uses its stock template."""

    template_name = widget.template_name or ""
    if template_name in _DAISY_TEMPLATES:
        stock_option, _, _ = _DAISY_TEMPLATES[template_name]
        return getattr(widget, "option_template_name", None) == stock_option
    for widget_type in type(widget).__mro__:
        if widget_type in WIDGET_CLASSES:
            return template_name == getattr(widget_type, "template_name", None)
        if (
            widget_type.__module__ == "django.forms.widgets"
            and "template_name" in widget_type.__dict__
        ):
            return template_name == cast(
                str | None, getattr(widget_type, "template_name", None)
            )
    return False


def _uses_stock_template(widget: Widget) -> bool:
    template_name = widget.template_name or ""
    if template_name.startswith("daisy_forms/"):
        return True
    if (
        template_name not in _DAISY_TEMPLATES
        and type(widget).__module__ == "django.forms.widgets"
    ):
        return True
    return _uses_registered_stock_template(widget)


class DaisyBoundField(BoundField):
    """A Django bound field that adds daisyUI classes without mutating widgets."""

    template_override: str | None = None
    label_class: str | None = None
    wrapper_class: str | None = None

    extra_attrs: Mapping[str, str | bool] = MappingProxyType({})

    choice_layout: str | None = None
    prefix: str | None = None
    suffix: str | None = None

    def __init__(self, form: BaseForm, field: Field, name: str) -> None:
        super().__init__(form, field, name)
        options = _declared_field_options(form, name)
        if options:
            self.apply_options(
                (key, option_text(value)) for key, value in options.items()
            )

    def apply_options(self, options: Iterable[tuple[str, str | bool]]) -> None:
        """Apply ``{% daisy_field %}``-style options to this bound field."""

        extra_attrs = dict(self.extra_attrs)
        for name, value in options:
            if name in _FIELD_OPTION_ATTRIBUTES:
                setattr(self, _FIELD_OPTION_ATTRIBUTES[name], str(value))
            elif name == "class":
                extra_attrs["class"] = merge_class(
                    _str_or_none(extra_attrs.get("class")), str(value)
                )
            else:
                extra_attrs[name] = value
        self.extra_attrs = extra_attrs

    @property
    def template_name(self) -> str:
        """Return the template override if set, otherwise Django's field template."""
        if self.template_override is not None:
            if not self.template_override.strip():
                raise TemplateDoesNotExist(
                    "Daisy field template overrides cannot be blank."
                )
            return self.template_override
        return super().template_name

    def build_widget_attrs(
        self, attrs: dict[str, str | bool], widget: Widget | None = None
    ) -> dict[str, str | bool]:
        widget = widget or self.field.widget
        built = super().build_widget_attrs(attrs, widget)
        if not _uses_stock_template(widget):
            return built
        base_class = daisy_class_for(widget, str(built.get("type") or "") or None)
        if base_class is None or widget.is_hidden:
            return built

        classes = list(
            dict.fromkeys(
                token
                for token in (
                    base_class,
                    f"{base_class}-error" if self.errors else None,
                    *str(widget.attrs.get("class", "")).split(),
                    *str(built.get("class", "")).split(),
                )
                if token
            )
        )
        has_addons = bool(self.prefix or self.suffix)
        if base_class == "input" and has_addons:
            classes = [class_name for class_name in classes if class_name != "w-full"]
            if "join-item" not in classes:
                classes.append("join-item")
            if "flex-1" not in classes:
                classes.append("flex-1")
        if (
            base_class in _SIZED_CLASSES
            and "w-full" not in classes
            and not (base_class == "input" and has_addons)
        ):
            classes.append("w-full")
        built["class"] = " ".join(classes)
        return built

    def as_widget(
        self,
        widget: Widget | None = None,
        attrs: dict[str, str | bool] | None = None,
        only_initial: bool = False,
    ) -> SafeString:
        widget = copy.copy(widget or self.field.widget)
        if self.choice_layout is not None:
            if self.choice_layout != "inline":
                raise TemplateSyntaxError("choices must be set to 'inline'.")
            if not isinstance(widget, (RadioSelect, CheckboxSelectMultiple)) or not (
                _uses_registered_stock_template(widget)
            ):
                raise TemplateSyntaxError(
                    "choices='inline' requires a stock RadioSelect or "
                    "CheckboxSelectMultiple widget."
                )

        has_addons = bool(self.prefix or self.suffix)
        if has_addons:
            effective_attrs = dict(attrs or {})
            effective_attrs.update(self.extra_attrs)
            input_type = effective_attrs.get("type")
            if input_type is None:
                input_type = widget.attrs.get("type") or getattr(
                    widget, "input_type", None
                )
            base_class = daisy_class_for(
                widget, str(input_type) if input_type is not None else None
            )
            is_non_text_input = (
                isinstance(widget, Input)
                and str(input_type or "") in _NON_TEXT_INPUT_TYPES
            )
            if (
                not _uses_registered_stock_template(widget)
                or widget.is_hidden
                or base_class != "input"
                or is_non_text_input
            ):
                raise TemplateSyntaxError(
                    "prefix and suffix require a stock widget rendered with "
                    "daisyUI's input component."
                )

        daisy_templates = _DAISY_TEMPLATES.get(widget.template_name or "")
        if daisy_templates is not None:
            stock_option, daisy_template, option_template = daisy_templates
            current_option = getattr(widget, "option_template_name", None)
            if current_option == stock_option:
                widget.template_name = daisy_template
                if option_template:
                    cast(Any, widget).option_template_name = option_template
        if self.choice_layout == "inline":
            inline_template = _INLINE_DAISY_TEMPLATES.get(widget.template_name or "")
            if inline_template is None:
                raise TemplateSyntaxError(
                    "choices='inline' requires a stock RadioSelect or "
                    "CheckboxSelectMultiple widget."
                )
            widget.template_name = inline_template
        merged_attrs = cast(dict[str, str | bool], dict(attrs or {}))
        for key, value in self.extra_attrs.items():
            if key == "class" and isinstance(value, str):
                merged_attrs[key] = merge_class(
                    _str_or_none(merged_attrs.get("class")), value
                )
            else:
                merged_attrs[key] = value
        rendered_widget = super().as_widget(widget, merged_attrs, only_initial)
        if not has_addons:
            return rendered_widget

        input_classes = str(
            self.build_widget_attrs(dict(merged_attrs), widget).get("class", "")
        ).split()
        addon_class = " ".join(
            [
                "input",
                *(token for token in input_classes if _ADDON_MODIFIER_RE.match(token)),
                "join-item",
                "w-auto",
            ]
        )
        prefix = (
            format_html('<span class="{}">{}</span>', addon_class, self.prefix)
            if self.prefix
            else ""
        )
        suffix = (
            format_html('<span class="{}">{}</span>', addon_class, self.suffix)
            if self.suffix
            else ""
        )
        return format_html(
            '<div class="join w-full">{}{}{}</div>',
            prefix,
            rendered_widget,
            suffix,
        )

    def as_hidden(
        self,
        attrs: dict[str, str | bool] | None = None,
        **kwargs: object,
    ) -> SafeString:
        """Render the hidden value without visible-only field options."""

        clone = copy.copy(self)
        clone.choice_layout = None
        clone.prefix = None
        clone.suffix = None
        clone.extra_attrs = MappingProxyType({})
        return BoundField.as_hidden(clone, attrs, **kwargs)
