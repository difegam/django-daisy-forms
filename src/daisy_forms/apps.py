from django.apps import AppConfig


class DaisyFormsConfig(AppConfig):
    """App config that registers the package's system checks."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "daisy_forms"

    def ready(self) -> None:
        """Import the checks module so its system checks register."""
        from . import checks  # noqa: F401
