# Themes

daisyUI themes are plain CSS. Set `data-theme` and every form inside picks up the colors. The package has no theme setting.

![The same signup form switching between the dark, cupcake, synthwave, nord, and retro daisyUI themes](../assets/demo/themes.gif)

## Apply a theme

Set `data-theme` on `<html>` to theme the whole page:

```html
<html data-theme="cupcake">
```

Set it on any container, including a single form, to theme only that part:

```html
<form method="post" data-theme="cupcake">
  {{ form }}
</form>
```

The form renders the same markup in every theme. Only the CSS variables change.

## Theme list

daisyUI 5 ships the themes in its [theme documentation](https://daisyui.com/docs/themes/): `light` (default), `dark`, `cupcake`, `bumblebee`, `emerald`, `corporate`, `synthwave`, `retro`, `cyberpunk`, `valentine`, `halloween`, `garden`, `forest`, `aqua`, `lofi`, `pastel`, `fantasy`, `wireframe`, `black`, `luxury`, `dracula`, `cmyk`, `autumn`, `business`, `acid`, `lemonade`, `night`, `coffee`, `winter`, `dim`, `nord`, and `sunset`. That page is the source for the current list and previews.

## Switch themes at runtime

=== "Plain JavaScript"

    ```html
    <select onchange="document.documentElement.setAttribute('data-theme', this.value)">
      <option value="light">Light</option>
      <option value="dark">Dark</option>
      <option value="cupcake">Cupcake</option>
    </select>
    ```

=== "Alpine.js"

    ```html
    <div x-data="{ theme: 'light' }">
      <select x-model="theme">
        <option value="light">Light</option>
        <option value="dark">Dark</option>
      </select>

      <form :data-theme="theme">
        <!-- Form uses the selected theme -->
      </form>
    </div>
    ```

!!! warning "Inline handlers and CSP"

    The plain JavaScript tab uses an inline `onchange` handler, which a strict Content Security Policy blocks. Attach the listener from a script file instead. The `{% daisy_field %}` tag rejects inline handlers on fields for the same reason; this applies to your own markup only.

## Follow the system preference

Add a script to the page `<head>` so the theme is set before first paint:

```html
<script>
  const theme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', theme);
</script>
```

daisyUI can also do this in CSS, with no script. Mark one theme as the default and one as the dark preference:

```css
@plugin "daisyui" {
  themes: light --default, dark --prefersdark;
}
```

The `--prefersdark` theme applies when the visitor's system prefers dark mode and no `data-theme` is set. See the [daisyUI themes documentation](https://daisyui.com/docs/themes/).

## Custom themes

In Tailwind 4 and daisyUI 5, themes are configured in CSS with the `@plugin` directive, not in `tailwind.config.js`:

```css
@import "tailwindcss";
@plugin "daisyui";
@plugin "daisyui/theme" {
  name: "mytheme";
  default: false;
  color-scheme: light;

  /* --color-base-*, --color-primary, --color-secondary, ... */
}
@import "./daisy-forms.css";
```

Then select it:

```html
<html data-theme="mytheme">
```

A custom theme must define every color, radius, size, and effect variable. Copy the complete template from the [daisyUI themes documentation](https://daisyui.com/docs/themes/#how-to-add-a-new-custom-theme).

Next: [Troubleshooting](troubleshooting.md).
