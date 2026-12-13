# Django Cotton adoption for form UX

**Retrieved:** 2026-12-13\
**Question:** What should `django-daisy-forms` adopt from [django-cotton](https://github.com/wrabit/django-cotton) to improve form-template developer experience and adoption, especially with UnitBridge?

## Verdict

**Extend/wrap** the current integration with a documented, optional Cotton adapter pattern; do not make Cotton a runtime dependency or replace Django’s form-renderer API. Cotton is a template composition layer that can wrap the package’s field renderer, while Django `BoundField` and widget attributes remain the stable rendering contract. UnitBridge should own its `c-ub.field` adapter, page layout, HTMX response policy, and project-specific slots; the package should document the prop and attribute contract and keep the standard `{{ form }}` and `{% daisy_field %}` paths complete.

The highest-value lessons are Cotton’s explicit component prop declarations (`c-vars`), separation of declared props from passthrough HTML attributes (`attrs`), dictionary-based attribute forwarding (`:attrs`), class merging (`class:merge`), and named slots for trusted rendered adornments. One boundary matters: Cotton `attrs` are HTML attributes for the component template; they do not automatically become Django widget attributes when the template calls `{% daisy_field field %}`. UnitBridge’s current `ub.field` component puts `attrs` on its wrapper and renders the field separately. Preserve that distinction and configure widget behavior through Django widget attrs or the package’s field-tag API. [Cotton components](https://django-cotton.com/docs/components), [attribute proxying](https://django-cotton.com/docs/attribute-proxying), [c-vars](https://django-cotton.com/docs/c-vars), [c-slot](https://django-cotton.com/docs/c-slot), [UnitBridge field component](https://github.com/difegam/unit-bridge/blob/main/src/templates/cotton/ub/field.html)

## Prior art

| Alternative                                                                                                              | Type                                                    | Maturity                                                                                                        | Adoption evidence                                                                                                                                                 | Maintenance                                                                                                                                                                                        | License                                                                                           | Coverage                                                                                                                                                                                                                 |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [django-cotton](https://github.com/wrabit/django-cotton)                                                                 | Django template component framework                     | 2.10.0, marked Production/Stable in its package metadata; supports Python 3.8+ and Django 4.2 through below 7.0 | GitHub displayed about 1.2k stars on retrieval, a useful interest proxy but not proof of production usage; active release notes include third-party contributions | Current release dated 2026-12-07; active fixes and docs. History includes dynamic-attribute security fixes and boolean-attribute behavior changes, so follow current docs and pin supported ranges | MIT ([repository license](https://github.com/wrabit/django-cotton/blob/main/LICENSE))             | Reusable template components, prop defaults, arbitrary attribute forwarding, slots, variants, HTMX examples, `render_component()`. It does not replace Django field validation, widget semantics, or a DaisyUI renderer. |
| [Django template includes and partials](https://docs.djangoproject.com/en/6.1/ref/templates/language/#template-partials) | Built-in template composition                           | Stable Django APIs; `{% partial %}` is available starting in Django 6.0                                         | Framework built-in, no separate adoption count                                                                                                                    | Maintained as part of Django; `include` remains available for the package’s Django 5.2 floor                                                                                                       | BSD-3-Clause Django license ([Django source](https://github.com/django/django/blob/main/LICENSE)) | File-local or reusable template fragments. Useful for field/form fragments, but does not provide Cotton’s component prop/attribute contract.                                                                             |
| [django-daisy-forms](https://github.com/difegam/django-daisy-forms) field renderer and `{% daisy_field %}`               | Django form renderer, templates, and field template tag | 0.x/Alpha package metadata; feature set is actively evolving                                                    | Package is new and has limited independent adoption evidence; UnitBridge PR #125 is a concrete pilot                                                              | Maintained in this repository; the renderer keeps standard Django form/widget semantics                                                                                                            | MIT ([repository](https://github.com/difegam/django-daisy-forms))                                 | Standard form, formset, and individual field rendering; DaisyUI classes; safe per-field class/attribute overrides. A thin Cotton component can compose this output without moving Cotton into the package.               |

## Wedge

The defensible wedge is a **renderer-first DaisyUI field contract with optional component composition**. Cotton demonstrates how to make field composition pleasant: declare component-level inputs such as `field`, `hide_label`, and a wrapper `class`; expose defaults in `c-vars`; and use named slots for app-owned adornments. Keep the two attribute channels distinct: Cotton `attrs` land on markup in the component template, while Django widget attributes affect the control rendered by the field. The package already distinguishes `wrapper_class` (field group layout) from `class` (widget classes), while Django widget attrs carry `hx-*`, `data-*`, `aria-*`, and Alpine attributes. [Package per-field API](../guide/per-field-control.md), [Cotton reusable form fields](https://django-cotton.com/docs/form-fields), [Cotton attributes](https://django-cotton.com/docs/attributes)

Recommended adapter shape for a consuming project:

```django
{# templates/cotton/ub/field.html #}
<c-vars field hide_label wrapper_class="" />
<div class="min-w-0 w-full {{ wrapper_class }}">
  {% if hide_label %}
    {% daisy_field field label_class="sr-only" widget_attrs=attrs %}
  {% else %}
    {% daisy_field field widget_attrs=attrs %}
  {% endif %}
</div>
```

This example intentionally limits `wrapper_class` to layout and forwards the remaining Cotton attributes to the widget through the package's new `widget_attrs` mapping option. Attributes such as `hx-*`, Alpine, `data-*`, and ordinary ARIA attrs follow Django's widget rendering and escaping; package-managed accessibility attrs and inline event handlers remain rejected. Cotton can forward `:attrs="attrs"` between Cotton components, but the receiving component must explicitly map them to the widget rather than emit them on the wrapper. [Cotton attributes](https://django-cotton.com/docs/attributes), [attribute proxying](https://django-cotton.com/docs/attribute-proxying), [package template-tag API](../reference/template-tags.md)

Adopt these DX patterns in docs and recipes:

- **Declare component inputs explicitly.** Use Cotton `c-vars` for semantic inputs such as `field`, `hide_label`, `label_class`, and `wrapper_class`. Defaults should be visible in the declaration rather than hidden in template conditionals.
- **Preserve passthrough attributes deliberately.** Cotton's `attrs` and `:attrs` work between Cotton components. Pass the final bag to `{% daisy_field widget_attrs=attrs %}` so it goes to the Django widget, where the package's allowlist and Django escaping apply. Never copy attributes onto both wrapper and widget.
- **Define merge ownership.** Cotton's `class:merge` merges a component's own `class` default with the caller-provided `class`; it is not a generic class-merging API. Use it on the wrapper only when the component contract names caller `class` as the wrapper class. If `class` means widget class, expose `wrapper_class` separately and merge that intentionally in the wrapper markup. [Cotton c-vars](https://django-cotton.com/docs/c-vars)
- **Use slots only for rendered adornments.** A named slot is suitable for project-owned leading/trailing icons or help affordances. Keep the package’s `prefix` and `suffix` text escaped; do not add a generic “safe HTML prefix” API just to match component slots. [Cotton slots](https://django-cotton.com/docs/c-slot)
- **Keep global configuration small.** The package’s `FORM_RENDERER` setup remains its single global integration point. Cotton’s own `COTTON_DIR`, naming, and isolation settings belong to the host app. The package should not mutate a project’s `TEMPLATES` loaders or Cotton settings. [Django form renderers](https://docs.djangoproject.com/en/6.1/ref/forms/renderers/), [Cotton configuration](https://django-cotton.com/docs/configuration)
- **Teach fragments as composition, not a second renderer.** Cotton documents `render_component()` for view-returned components and HTMX examples that pass `hx-*` attributes through components. In UnitBridge, the view still selects a fragment and response status; Cotton composes the fragment and `django-daisy-forms` renders its fields. [Cotton HTMX examples](https://django-cotton.com/docs/htmx-examples), [Django partials](https://docs.djangoproject.com/en/6.1/ref/templates/language/#template-partials)

### Configuration and attribute ownership

| Concern                                                            | Owner                           | Recommended handling                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------ | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Package-wide Django field rendering                                | Host project's Django settings  | Configure `FORM_RENDERER = "daisy_forms.renderers.DaisyFormRenderer"` (or the horizontal renderer); this is the package's global integration point. [Django renderer configuration](https://docs.djangoproject.com/en/6.1/ref/forms/renderers/)                                |
| Cotton component discovery, naming, and isolation                  | Host project's Cotton settings  | Leave `COTTON_DIR`, `COTTON_BASE_DIR`, `COTTON_SNAKE_CASED_NAMES`, and `COTTON_ISOLATE_BY_DEFAULT` under app ownership; don't change them from this package. Defaults and implications are documented by [Cotton configuration](https://django-cotton.com/docs/configuration). |
| Semantic component inputs (`field`, `hide_label`, `wrapper_class`) | App-owned Cotton adapter        | Declare with `<c-vars>` so they don't leak into rendered HTML attrs.                                                                                                                                                                                                           |
| Widget `class`, `hx-*`, `aria-*`, `data-*`, Alpine attrs           | Django widget / field rendering | Put persistent values in the form widget's `attrs`, or use explicit named args in `{% daisy_field %}` for one-off overrides. The tag applies its allowlist and Django widget escaping.                                                                                         |
| Wrapper layout classes and project icon markup                     | App-owned Cotton adapter        | Use a separate `wrapper_class` prop and Cotton slots/markup. Keep wrapper attrs and widget attrs distinct.                                                                                                                                                                     |
| HTMX fragment selection and response status                        | Host view                       | Return the relevant template fragment and status for the request; don't embed endpoint-specific response policy in the renderer package.                                                                                                                                       |

## Technical challenge

**Riskiest assumption:** Cotton’s attribute bag can preserve the package’s field-widget contract through UnitBridge’s thin wrapper without confusing wrapper attributes, widget attributes, and Cotton component props.

Stress-test that boundary with a small adapter contract covering: a normal input with `hx-post`, `hx-trigger`, and `data-*`; generated `aria-describedby` and `aria-invalid` remaining intact; a caller-supplied widget class plus a distinct responsive `wrapper_class`; a hidden-label field; a file or select widget; and an invalid HTMX response. Assert each attribute lands exactly once on the intended element, values are escaped, `False`/`None` boolean attributes are omitted, and `True` boolean attributes render as boolean attributes. Cotton 2.10.0 changed this boolean handling and introduced short dynamic attribute syntax; its 2.7–2.9 release history also records dynamic-attribute security fixes, so the consuming app should set a supported Cotton range and rely on the current escaping behavior rather than constructing raw HTML. [Cotton 2.10.0 release](https://github.com/wrabit/django-cotton/releases/tag/2.10.0), [Cotton 2.9.0 release](https://github.com/wrabit/django-cotton/releases/tag/2.9.0), [Cotton 2.7.1 release](https://github.com/wrabit/django-cotton/releases/tag/2.7.1)

For compatibility, keep package templates usable on Django 5.2. Native `{% partial %}` arrived in Django 6.0, so host applications may use it if their own Django floor is 6.0+, but the package should not require it while supporting 5.2. Django’s `TEMPLATES` configuration supports registering template libraries and builtins; Cotton also has independent setup and settings. Do not conflate package renderer registration with Cotton configuration. [Django template partials](https://docs.djangoproject.com/en/6.1/ref/templates/language/#template-partials), [Django template libraries](https://docs.djangoproject.com/en/6.1/topics/templates/#custom-libraries), [Cotton configuration](https://django-cotton.com/docs/configuration)

## Scope challenge

### P0: prove the adapter contract

- Document one copyable Cotton adapter recipe that composes `{% daisy_field %}` and clearly separates `field`, wrapper props, and widget attributes. **Done:** the tag now accepts a validated `widget_attrs` mapping.
- Verify HTMX, ARIA, Alpine, `data-*`, class merge, boolean attributes, and escaping through one or more wrapper layers. Package coverage now checks mapping forwarding, boolean values, and rejection of unsafe/managed attrs; an end-to-end UnitBridge Cotton integration check is still needed.
- Keep full-page and HTMX fragment examples on the same field rendering path; UnitBridge selects fragments/statuses.
- Keep package templates compatible with Django 5.2. Use `{% partial %}` only in host projects whose minimum Django version includes it.
- Keep Cotton optional: installation and settings remain app-owned.

### P1: reduce maintenance and improve discovery

- Add a short “Using with Django Cotton” guide and a minimal app-owned adapter example; link it from setup, HTMX, and template customization docs. **Done:** see [Django Cotton](../guide/cotton.md).
- Explain attribute destinations in a table: `class` → widget, `wrapper_class` → outer field group, other permitted HTML attributes → widget, semantic Cotton props → component only.
- Keep `widget_attrs` narrowly scoped to widget HTML attributes; do not add a generic `attrs` argument that could be confused with Cotton's wrapper attrs or Django's widget attrs.
- Add integration coverage in UnitBridge or a tiny compatibility fixture, not a hard Cotton dependency in the package’s core test matrix.
- Document minimum supported Cotton version only if the recipe relies on version-specific syntax; otherwise describe the tested range as a compatibility note.

### P2: cuts and deferrals

- **Cut:** required Cotton dependency, package-owned `c-...` component namespace, Cotton settings auto-configuration, and app-specific icon components.
- **Defer:** a formal optional-extra integration package until multiple independent consumers request the same adapter and the package can own its upgrade/testing cost.
- **Defer:** a generalized slot or safe-HTML field API. Keep arbitrary rendered content in host templates.
- **Avoid under-engineering:** do not hand-build strings of HTML attributes or send one attribute bag to both the wrapper and widget.

## Change-course threshold

After the UnitBridge adapter lands, review at least 20 real field call sites (or all sites if fewer). Reconsider a package-maintained optional integration only if at least three independent consuming projects use Cotton and at least 20% of their adapters need the same package-owned compatibility logic, or if repeated user reports show that the documented recipe is insufficient. Reconsider package-level slots only if multiple projects need the same semantic adornment contract and can use it without a trusted-HTML escape hatch.

## Caveats

- Retrieval date is 2026-12-13. Cotton’s release and configuration details are mutable; recheck the docs before setting a minimum version.
- Context7 resolved Cotton as `/wrabit/django-cotton` and its current documentation was consulted for component props, attributes, forwarding, slots, configuration, and HTMX. Official Cotton docs and GitHub release notes are linked inline; Django claims link to official Django docs.
- Cotton’s package metadata declares version 2.10.0, Django `>=4.2,<7.0`, Python `>=3.8,<4`, MIT license, and Production/Stable classifier in the [`pyproject.toml`](https://github.com/wrabit/django-cotton/blob/main/pyproject.toml). GitHub’s release notes show 2.10.0 published 2026-12-07.
- The GitHub star count is only a rough adoption proxy, not a measure of deployments or active users.
- DeepWiki was attempted via the documented CLI but npm registry DNS resolution failed in this environment. No conclusion relies on DeepWiki; the report uses Cotton’s own docs/repository, Context7’s docs index, and official Django docs.
- The adapter pattern is documented and the package's `widget_attrs` mapping has direct rendering and validation coverage. An end-to-end test against UnitBridge's own Cotton component remains a consuming-project integration check; this package does not add Cotton as a runtime dependency.
