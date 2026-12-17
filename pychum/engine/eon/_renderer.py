import os

from jinja2 import Environment, FileSystemLoader

from pychum.engine.eon._dataclasses import EonConfig, NWChemSocketConfig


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
