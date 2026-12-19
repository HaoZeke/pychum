import math
import re
from dataclasses import dataclass, field
from pathlib import Path

_ELEMENT = re.compile(r"[A-Za-z][A-Za-z0-9]*")


@dataclass
class NWChemAtom:
    symbol: str
    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        if _ELEMENT.fullmatch(self.symbol) is None:
            msg = f"NWChem atom symbol must be an element label, got {self.symbol!r}"
            raise ValueError(msg)
        for name, coord in (("x", self.x), ("y", self.y), ("z", self.z)):
            if isinstance(coord, bool) or not isinstance(coord, (int, float)):
                msg = f"NWChem coordinate {name} must be a real number"
                raise TypeError(msg)
            if not math.isfinite(float(coord)):
                msg = f"NWChem coordinate {name} must be finite, got {coord!r}"
                raise ValueError(msg)


@dataclass
class NWChemSocketConfig:
    atoms: list[NWChemAtom]
    settings_path: Path
    socket_address: str
    unix_mode: bool = False
    mem_in_gb: int = 2
    output_path: Path = field(default_factory=lambda: Path("nwchem_socket.nwi"))

    def __post_init__(self) -> None:
        self.settings_path = Path(self.settings_path)
        self.output_path = Path(self.output_path)
        if isinstance(self.mem_in_gb, bool) or not isinstance(self.mem_in_gb, int):
            msg = "mem_in_gb must be an integer"
            raise TypeError(msg)
        if self.mem_in_gb < 1:
            msg = "mem_in_gb must be >= 1"
            raise ValueError(msg)
        self._check_token("socket_address", self.socket_address)
        self._check_token("settings filename", self.settings_path.name)

    @staticmethod
    def _check_token(label: str, text: object) -> None:
        # Unquoted in nwchem_socket.jinja. Whitespace or '#' starts a new token.
        if not isinstance(text, str) or text == "":
            msg = f"{label} must be a single token"
            raise ValueError(msg)
        if any(ch.isspace() or ch in "\"'#\x00" for ch in text):
            msg = f"{label} must be a single token"
            raise ValueError(msg)


@dataclass
class EonMainConfig:
    job: str = "minimization"
    temperature: float = 300.0
    random_seed: int | None = None


@dataclass
class EonPotentialConfig:
    potential: str = "lj"


@dataclass
class EonDebugConfig:
    """eOn ``[Debug]`` INI options (matches ``ParametersOptions.h``)."""

    write_movies: bool = False
    write_movies_interval: int = 1
    write_deprecated_outs: bool = False
    estimate_neb_eigenvalues: bool = False

    def __post_init__(self) -> None:
        interval = self.write_movies_interval
        if isinstance(interval, bool) or not isinstance(interval, int):
            msg = "write_movies_interval must be an int"
            raise TypeError(msg)
        if interval < 1:
            msg = "write_movies_interval must be >= 1"
            raise ValueError(msg)


@dataclass
class EonConfig:
    """Structured eOn ``config.ini`` specification."""

    main: EonMainConfig = field(default_factory=EonMainConfig)
    potential: EonPotentialConfig = field(default_factory=EonPotentialConfig)
    debug: EonDebugConfig = field(default_factory=EonDebugConfig)
    extra_sections: dict[str, dict[str, object]] = field(default_factory=dict)
    write_movies: bool | None = None

    def __post_init__(self) -> None:
        if self.write_movies is not None:
            self.debug.write_movies = self.write_movies
        else:
            self.write_movies = self.debug.write_movies
