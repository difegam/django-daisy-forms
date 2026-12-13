import re
from pathlib import Path

from daisy_forms.classes import all_classes


def selector(class_name: str) -> str:
    """Return the selector Tailwind writes, with special characters escaped."""

    return "." + re.sub(r"([^\w-])", r"\\\1", class_name)


compiled = Path(__file__).with_name("output.css").read_text()
missing = sorted(
    class_name for class_name in all_classes() if selector(class_name) not in compiled
)
if missing:
    raise SystemExit(f"Compiled CSS is missing classes: {', '.join(missing)}")
