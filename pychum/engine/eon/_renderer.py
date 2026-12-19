import math
import os
import re

from jinja2 import Environment, FileSystemLoader, select_autoescape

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


# rgconf 0.6.0 has no INI alias for the eOn [Debug] snake_case keys.
# Canonical form is the section `debug` plus camelCase parameter names.
_RGCONF_DEBUG_KEYS = {
    "write_movies_interval": "writeMoviesInterval",
    "write_movies": "writeMovies",
}
# Present in eOn ParametersOptions.h, absent from the rgconf 0.6.0 schema.
_RGCONF_DEBUG_OMIT = frozenset({"write_deprecated_outs", "estimate_neb_eigenvalues"})
_MISSING_RGCONF_NATIVE = "neither rgconf._core nor librgconf_c_abi"
_INI_SECTION = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _.-]*")
_INI_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_INI_VALUE_FORBIDDEN = "\n\r\x00#;[]"


def _ini_for_rgconf(text: str) -> str:
    """Map legacy eOn Debug lines onto the rgconf 0.6.0 canonical INI form.

    ``render`` keeps ``[Debug] write_movies`` because that is what eOn reads.
    ``resolve_ini_detailed`` rejects that spelling and accepts
    ``[debug] writeMovies`` / ``writeMoviesInterval``. Keys with no 0.6.0
    parameter are left in the eOn file and omitted from the rgconf text.
    """
    if not text:
        return text
    lines: list[str] = []
    in_debug = False
    for line in text.splitlines():
        stripped = line.strip()
        bracketed = stripped.startswith("[") and stripped.endswith("]")
        section_line = bracketed and stripped.count("[") == 1
        if section_line:
            name = stripped[1:-1].strip()
            in_debug = name in {"Debug", "debug"}
            lines.append("[debug]" if in_debug else line)
            continue
        if in_debug and stripped and not stripped.startswith(("#", ";")) and "=" in line:
            key, _, rest = stripped.partition("=")
            key = key.strip()
            if key in _RGCONF_DEBUG_OMIT:
                continue
            mapped = _RGCONF_DEBUG_KEYS.get(key, key)
            lines.append(f"{mapped} = {rest.strip()}")
            continue
        lines.append(line)
    body = "\n".join(lines)
    if text.endswith("\n"):
        return body + "\n"
    return body


def _resolve_eon_ini(rgconf, text: str, source: str) -> dict[str, object]:
    """Resolve eOn INI text through rgconf. No local INI parsing."""
    if not isinstance(source, str) or any(ch in source for ch in "\n\r\x00"):
        msg = "rgconf source label must be a single-line string"
        raise ValueError(msg)
    if not isinstance(text, str) or "\x00" in text:
        msg = "eOn INI text must be a string without NUL"
        raise ValueError(msg)
    try:
        resolved = rgconf.resolve_ini_detailed(
            _EON_LEGACY_INI, _ini_for_rgconf(text), source
        )
    except ValueError:
        raise
    except RuntimeError as exc:
        # The PyO3 extension raises ValueError. The ctypes fallback raises
        # RuntimeError with the same text. Keep the missing-library error.
        message = str(exc)
        if _MISSING_RGCONF_NATIVE in message:
            raise
        raise ValueError(message) from exc
    fields = resolved.get("fields") if isinstance(resolved, dict) else None
    if not isinstance(resolved, dict) or not isinstance(fields, dict):
        msg = "rgconf.resolve_ini_detailed did not return a detailed resolution"
        raise TypeError(msg)
    return resolved


def _format_ini_value(value: object) -> str:
    if isinstance(value, bool):
        text = "true" if value else "false"
    elif isinstance(value, float):
        if not math.isfinite(value):
            msg = f"INI value must be finite, got {value!r}"
            raise ValueError(msg)
        text = str(value)
    elif isinstance(value, int):
        text = str(value)
    elif isinstance(value, str):
        text = value
    else:
        text = str(value)
    if any(ch in text for ch in _INI_VALUE_FORBIDDEN):
        msg = f"INI value contains a control character or comment marker: {text!r}"
        raise ValueError(msg)
    return text


def _check_ini_section(name: str) -> None:
    if name.strip() != name or _INI_SECTION.fullmatch(name) is None:
        msg = f"unsafe INI section name: {name!r}"
        raise ValueError(msg)


def _check_ini_key(key: object) -> str:
    if not isinstance(key, str) or _INI_KEY.fullmatch(key) is None:
        msg = f"unsafe INI key: {key!r}"
        raise ValueError(msg)
    return key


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
        seen: set[str] = set()
        for idx, (section, entries) in enumerate(sections):
            _check_ini_section(section)
            folded = section.casefold()
            if folded in seen:
                msg = f"duplicate INI section: {section!r}"
                raise ValueError(msg)
            seen.add(folded)
            if idx > 0:
                lines.append("")
            lines.append(f"[{section}]")
            for key, value in entries:
                safe_key = _check_ini_key(key)
                lines.append(f"{safe_key} = {_format_ini_value(value)}")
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
        # .jinja engine text must not be HTML-escaped (ampersands in paths).
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(default=False, default_for_string=False),
        )
        self.env.trim_blocks = True
        self.env.lstrip_blocks = True

    def render(self, template_name: str):
        template = self.env.get_template(template_name)
        context = {
            "config": self.config,
        }
        return template.render(context)
