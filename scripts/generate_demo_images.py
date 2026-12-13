"""Capture responsive screenshots for the field adapter demo."""

from __future__ import annotations

import argparse
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Thread
from typing import Final
from wsgiref.simple_server import WSGIServer, make_server

from django.core.wsgi import get_wsgi_application
from playwright.sync_api import sync_playwright

_DEFAULT_OUTPUT_DIR: Final = Path("docs/assets/demo")
_VIEWPORTS: Final[dict[str, dict[str, int]]] = {
    "desktop": {"width": 1280, "height": 900},
    "mobile": {"width": 390, "height": 844},
}
_COLOR_SCHEMES: Final = ("light", "dark")

__all__ = ["get_cli", "main"]


def get_cli() -> argparse.ArgumentParser:
    """Build and return the image generator argument parser."""

    parser = argparse.ArgumentParser(
        prog="generate-demo-images",
        description="Capture the field adapter demo at mobile and desktop widths.",
        epilog="Example: just demo-images",
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        dest="output_dir",
        type=Path,
        default=_DEFAULT_OUTPUT_DIR,
        help="directory for generated PNG files (default: docs/assets/demo)",
    )
    return parser


@contextmanager
def _preview_server() -> Iterator[str]:
    server: WSGIServer = make_server("127.0.0.1", 0, get_wsgi_application())
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def _capture_images(*, base_url: str, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            for scheme in _COLOR_SCHEMES:
                for name, viewport in _VIEWPORTS.items():
                    page = browser.new_page(viewport=viewport, color_scheme=scheme)
                    try:
                        response = page.goto(
                            f"{base_url}/__preview__/", wait_until="networkidle"
                        )
                        if response is None or not response.ok:
                            raise RuntimeError(
                                f"Could not load the field preview at {viewport}."
                            )
                        page.locator('[data-testid="component-demo"]').screenshot(
                            path=str(output_dir / f"widget-attrs-{scheme}-{name}.png"),
                            animations="disabled",
                        )
                    finally:
                        page.close()
        finally:
            browser.close()


def main(*, output_dir: Path) -> None:
    """Capture the field adapter demo screenshots."""

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tests.settings")
    with _preview_server() as base_url:
        _capture_images(base_url=base_url, output_dir=output_dir)


if __name__ == "__main__":
    _parser = get_cli()
    _args = _parser.parse_args()
    main(output_dir=_args.output_dir)
