import os
import re
from dataclasses import replace

from jinja2 import Environment, FileSystemLoader, select_autoescape

from pychum.engine.orca._dataclasses import BlockType, OrcaConfig

_BLOCK_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*")


def _orca_escape(value: object) -> str:
    """Escape a value that is placed inside ORCA double quotes."""
    text = "" if value is None else str(value)
    if any(ch in text for ch in "\n\r\x00"):
        msg = "ORCA quoted field contains a newline or NUL"
        raise ValueError(msg)
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _block_name(key: object) -> str:
    if isinstance(key, BlockType):
        return key.value
    if isinstance(key, str):
        return key
    msg = f"ORCA block key must be a string or BlockType, got {type(key).__name__}"
    raise TypeError(msg)


def _require_block_name(name: str, kind: str) -> None:
    if _BLOCK_NAME.fullmatch(name) is None:
        msg = f"unsafe ORCA {kind} name: {name!r}"
        raise ValueError(msg)


def _normalize_blocks(blocks: dict) -> dict[str, object]:
    normalized: dict[str, object] = {}
    for key, block in blocks.items():
        name = _block_name(key)
        _require_block_name(name, "block")
        normalized[name] = block
    return normalized


def _validate_extra_blocks(extra: object) -> None:
    if not extra:
        return
    if not isinstance(extra, dict):
        msg = "extra_blocks must be a dict of block name to text"
        raise TypeError(msg)
    for name in extra:
        if not isinstance(name, str):
            msg = f"unsafe ORCA extra block name: {name!r}"
            raise ValueError(msg)
        _require_block_name(name, "extra block")


class OrcaInputRenderer:
    def __init__(self, config: OrcaConfig):
        self.config = config
        # Determine the package path to access the templates
        package_path = os.path.dirname(os.path.abspath(__file__))
        template_dir = os.path.join(package_path, "_blocks")
        # .jinja engine text must not be HTML-escaped (coordinates and quotes).
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(default=False, default_for_string=False),
        )
        self.env.trim_blocks = True
        self.env.lstrip_blocks = True
        self.env.rstrip_blocks = True
        self.env.filters["orca_escape"] = _orca_escape

    def _template_config(self):
        config = self.config
        if isinstance(config, dict):
            blocks = _normalize_blocks(dict(config.get("blocks") or {}))
            _validate_extra_blocks(config.get("extra_blocks") or {})
            copied = dict(config)
            copied["blocks"] = blocks
            return copied
        _validate_extra_blocks(config.extra_blocks)
        return replace(config, blocks=_normalize_blocks(config.blocks))

    def render(self, template_name: str):
        template = self.env.get_template(template_name)
        context = {"config": self._template_config()}
        return template.render(context).replace("\n\n", "\n")
