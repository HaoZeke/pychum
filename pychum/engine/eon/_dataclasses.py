from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class NWChemAtom:
    symbol: str
    x: float
    y: float
    z: float


@dataclass
class NWChemSocketConfig:
    atoms: list[NWChemAtom]
    settings_path: Path
    socket_address: str
    unix_mode: bool = False
    mem_in_gb: int = 2
    output_path: Path = Path("nwchem_socket.nwi")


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
        if self.write_movies_interval < 1:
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
