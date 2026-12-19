import os

from jinja2 import Environment, FileSystemLoader

from pychum.engine.eon._dataclasses import EonConfig, NWChemSocketConfig

_EON_LEGACY_INI = "eonLegacyIni"
_RENDERED_SOURCE = "<rendered>"
_RGCONF_REQUIRED = (
    "rgconf is required to resolve eOn config.ini. "
    "Install the optional extra: pip install 'pychum[rgconf]'"
)


def _import_rgconf():
    """Import rgconf lazily, raising a clear Install hint if absent."""
    try:
        import rgconf  # noqa: PLC0415
    except ImportError as exc:
        raise ImportError(_RGCONF_REQUIRED) from exc
    return rgconf


def _import_rgconf_optional():
    """Return rgconf when it is installed, otherwise None."""
    try:
        import rgconf  # noqa: PLC0415
    except ImportError:
        return None
    return rgconf


def _resolve_eon_ini(rgconf, text: str, source: str) -> dict[str, object]:
    """Resolve eOn INI text through rgconf. No local INI parsing."""
    resolved = rgconf.resolve_ini_detailed(_EON_LEGACY_INI, text, source)
    if not isinstance(resolved, dict):
        msg = "rgconf.resolve_ini_detailed did not return a dict"
        raise TypeError(msg)
    return resolved


def _format_ini_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


class EonConfigRenderer:
    """Render an :class:`EonConfig` dataclass into eOn ``config.ini`` text."""

    def __init__(self, config: EonConfig):
        self.config = config

    def render(self) -> str:
        sections: list[tuple[str, list[tuple[str, object]]]] = [
            (
                "Main",
                [
                    ("job", self.config.main.job),
                    ("temperature", self.config.main.temperature),
                    *(
                        [("random_seed", self.config.main.random_seed)]
                        if self.config.main.random_seed is not None
                        else []
                    ),
                ],
            ),
            (
                "Potential",
                [("potential", self.config.potential.potential)],
            ),
            (
                "Debug",
                [
                    ("write_movies", self.config.debug.write_movies),
                    ("write_movies_interval", self.config.debug.write_movies_interval),
                    ("write_deprecated_outs", self.config.debug.write_deprecated_outs),
                    (
                        "estimate_neb_eigenvalues",
                        self.config.debug.estimate_neb_eigenvalues,
                    ),
                ],
            ),
        ]
        for section, entries in self.config.extra_sections.items():
            sections.append((section, list(entries.items())))

        lines: list[str] = []
        for idx, (section, entries) in enumerate(sections):
            if idx > 0:
                lines.append("")
            lines.append(f"[{section}]")
            for key, value in entries:
                lines.append(f"{key} = {_format_ini_value(value)}")
        return "\n".join(lines) + "\n"

    def _ini_text(self, text: str | None) -> str:
        return self.render() if text is None else text

    def resolve_with_rgconf(
        self,
        *,
        source: str = _RENDERED_SOURCE,
        text: str | None = None,
    ) -> dict[str, object]:
        """Resolve rendered eOn INI with ``rgconf.resolve_ini_detailed``.

        Raises:
            ImportError: ``rgconf`` is not installed. Install ``pychum[rgconf]``.
        """
        rgconf = _import_rgconf()
        return _resolve_eon_ini(rgconf, self._ini_text(text), source)

    def validate_with_rgconf(
        self,
        *,
        source: str = _RENDERED_SOURCE,
        text: str | None = None,
    ) -> dict[str, object] | None:
        """Validate rendered eOn INI when ``rgconf`` is installed.

        Returns ``None`` when ``rgconf`` is absent. Otherwise returns the same
        detailed resolution as :meth:`resolve_with_rgconf`. Errors from rgconf,
        including unknown keys and illegal values, propagate unchanged.
        """
        rgconf = _import_rgconf_optional()
        if rgconf is None:
            return None
        return _resolve_eon_ini(rgconf, self._ini_text(text), source)


class NWChemRenderer:
    def __init__(self, config: NWChemSocketConfig):
        self.config = config
        package_path = os.path.dirname(os.path.abspath(__file__))
        template_dir = os.path.join(package_path, "_blocks")
        self.env = Environment(loader=FileSystemLoader(template_dir), autoescape=True)
        self.env.trim_blocks = True
        self.env.lstrip_blocks = True

    def render(self, template_name: str):
        template = self.env.get_template(template_name)
        context = {
            "config": self.config,
        }
        return template.render(context)
