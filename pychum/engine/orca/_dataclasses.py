import math
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, fields
from enum import Enum

_ELEMENT = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_SCAN_RANGE_LEN = 2
_STR_BREAK = "\n\r\x00"


def _unwrap_optional(kind: object) -> object:
    args = getattr(kind, "__args__", ())
    non_none = [arg for arg in args if arg is not type(None)]
    if len(non_none) == 1 and len(args) == len(non_none) + 1:
        return non_none[0]
    return kind


def _enforce_scalars(obj: object) -> None:
    """Reject values that would break an unquoted or quoted ORCA line."""
    for item in fields(obj):
        value = getattr(obj, item.name)
        if value is None:
            continue
        kind = _unwrap_optional(item.type)
        label = item.name
        if kind is bool:
            if not isinstance(value, bool):
                msg = f"{label} must be a bool"
                raise TypeError(msg)
        elif kind is int:
            if isinstance(value, bool) or not isinstance(value, int):
                msg = f"{label} must be an int"
                raise TypeError(msg)
        elif kind is float:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                msg = f"{label} must be a real number"
                raise TypeError(msg)
            if not math.isfinite(float(value)):
                msg = f"{label} must be finite, got {value!r}"
                raise ValueError(msg)
        elif kind is str:
            if not isinstance(value, str):
                msg = f"{label} must be a string"
                raise TypeError(msg)
            if any(ch in value for ch in _STR_BREAK):
                msg = f"{label} contains a newline or NUL"
                raise ValueError(msg)


class BlockType(Enum):
    NEB = "neb"
    GEOM = "geom"


class OrcaBlock(ABC):
    @abstractmethod
    def block_type(self) -> BlockType:
        pass


@dataclass
class UnitConversion:
    inp: str
    out: str


@dataclass
class Atom:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    symbol: str | None = None
    is_ghost: bool = False
    embedding_potential: bool = False
    is_frozen: bool = False  # Not applied to anything but cartesian
    isotope: float | None = None
    nuclear_charge: float | None = None
    fragment_number: int | None = None
    is_dummy: bool = False
    point_charge: float | None = None
    bond_atom: int | None = None  # Index of bonded atom (for internal coordinates)
    bond_length: float | None = None  # Bond length (for internal coordinates)
    angle_atom: int | None = None  # Index of angle atom (for internal coordinates)
    angle: float | None = None  # Bond angle (for internal coordinates)
    dihedral_atom: int | None = None  # Index of dihedral atom (for internal coordinates)
    dihedral: float | None = None  # Dihedral angle (for internal coordinates)
    is_frozen_x: bool = False  # Cartesian only
    is_frozen_y: bool = False  # Cartesian only
    is_frozen_z: bool = False  # Cartesian only

    def __post_init__(self):
        _enforce_scalars(self)
        if self.point_charge is not None:
            self.symbol = "Q"
        elif self.symbol is None:
            msg = "Atom symbol is required unless it's a point charge."
            raise ValueError(msg)
        if self.symbol is None or _ELEMENT.fullmatch(self.symbol) is None:
            msg = f"Atom symbol must be an element label, got {self.symbol!r}"
            raise ValueError(msg)


@dataclass
class Coords:
    charge: int
    multiplicity: int
    fmt: str
    filedat: str = ""
    atoms: list[Atom] = field(default_factory=list)

    def __post_init__(self) -> None:
        _enforce_scalars(self)
        if self.filedat is None:
            self.filedat = ""
        if not isinstance(self.filedat, str):
            msg = "coords.filedat must be a string"
            raise TypeError(msg)
        if any(ch.isspace() or ch in '"\x00' for ch in self.filedat):
            msg = "coords.filedat must be a single filename token"
            raise ValueError(msg)


@dataclass
class GeomScan:
    atoms: list[int]
    range: list[float]
    points: int


@dataclass
class GeomBlock(OrcaBlock):
    bonds: list[GeomScan] = field(default_factory=list)
    dihedrals: list[GeomScan] = field(default_factory=list)
    angles: list[GeomScan] = field(default_factory=list)

    def __post_init__(self) -> None:
        expected = (
            ("bond", self.bonds, 2),
            ("angle", self.angles, 3),
            ("dihedral", self.dihedrals, 4),
        )
        for kind, scans, n_atoms in expected:
            for scan in scans:
                if len(scan.atoms) != n_atoms:
                    found = len(scan.atoms)
                    msg = f"{kind} scan requires {n_atoms} atom indices, got {found}"
                    raise ValueError(msg)
                if len(scan.range) != _SCAN_RANGE_LEN:
                    found = len(scan.range)
                    msg = f"{kind} scan range must be two numbers, got {found}"
                    raise ValueError(msg)
                if isinstance(scan.points, bool) or not isinstance(scan.points, int):
                    msg = f"{kind} scan points must be an int"
                    raise TypeError(msg)
                if scan.points < 1:
                    msg = f"{kind} scan points must be >= 1"
                    raise ValueError(msg)
                for index in scan.atoms:
                    if isinstance(index, bool) or not isinstance(index, int):
                        msg = f"{kind} scan atom index must be an int"
                        raise TypeError(msg)
                for endpoint in scan.range:
                    bad_type = isinstance(endpoint, bool) or not isinstance(
                        endpoint, (int, float)
                    )
                    if bad_type or not math.isfinite(float(endpoint)):
                        msg = f"{kind} scan range must be finite real numbers"
                        raise ValueError(msg)

    def block_type(self) -> BlockType:
        return BlockType.GEOM


@dataclass
class LBFGSSettings:
    reparam_on_restart: bool = False
    memory: int = 20
    precondition: bool = True
    dr: float = 0.002
    restart_on_maxmove: bool = True

    def __post_init__(self) -> None:
        _enforce_scalars(self)


@dataclass
class FIRESettings:
    init_damp: float = 0.1
    damp_decr: float = 0.99
    step_incr: float = 1.1
    step_decr: float = 0.5
    max_step: float = 5.0
    retention: int = 5

    def __post_init__(self) -> None:
        _enforce_scalars(self)


@dataclass
class ReparamSettings:
    interp: str = "linear"
    every: int = 0
    tol: float = 0.0

    def __post_init__(self):
        _enforce_scalars(self)
        valid_interps = {"linear", "cubic"}
        if self.interp.lower() not in valid_interps:
            msg = f"Interp must be one of {valid_interps}, got '{self.interp}'"
            raise ValueError(msg)


@dataclass
class ConvTolSettings:
    units: str = "Eh/Bohr"
    maxfp_i: float = 0.005
    rmsfp_i: float = 0.003
    maxf_ci: float = 0.0005
    rmsf_ci: float = 0.0003
    turn_on_ci: float = 0.02
    scale: int = 10

    def __post_init__(self) -> None:
        _enforce_scalars(self)


@dataclass
class IDPPSettings:
    tol_maxf: float = 0.01
    maxmove: float = 0.05
    alpha: float = 0.01
    nmax: int = 3000
    quatern: bool = True
    ksp: float = 1.0
    debug: bool = False

    def __post_init__(self) -> None:
        _enforce_scalars(self)


@dataclass
class OptimSettings:
    method: str = "LBFGS"
    maxmove: float = 0.2
    stepsize: float = 1.0
    maxiter: float = 500
    local: bool = False

    def __post_init__(self):
        _enforce_scalars(self)
        valid_methods = {"LBFGS", "VPO", "FIRE"}
        if self.method.upper() not in valid_methods:
            msg = f"Method must be one of {valid_methods}, got '{self.method}'"
            raise ValueError(msg)


@dataclass
class FreeEndSettings:
    use: bool = False
    opt_type: str = "PERP"
    ec: float = 0.0
    ec_end: float = 0.0
    kappa: float = 1.0

    def __post_init__(self):
        _enforce_scalars(self)
        valid_opt_types = {"PERP", "CONTOUR", "FULL"}
        if self.opt_type.upper() not in valid_opt_types:
            msg = f"opt_type must be one of {valid_opt_types}, got '{self.opt_type}'"
            raise ValueError(msg)


@dataclass
class ZoomSettings:
    tol_turn_on: float = 0.0
    offset: int = 2
    auto: bool = True
    tol_scale: int = 10
    alpha: float = 0.5
    interpolation: str = "linear"
    printfulltrj: bool = True

    def __post_init__(self):
        _enforce_scalars(self)
        valid_interpolations = {"linear", "cubic"}
        if self.interpolation.lower() not in valid_interpolations:
            msg = (
                f"interpolation must be one of {valid_interpolations}, "
                f"got {self.interpolation!r}"
            )
            raise ValueError(msg)


@dataclass
class SpringSettings:
    spring_kind: str = "image"
    const1: float = 0.01
    const2: float = 0.1
    energy_weighted: bool = True
    perpspring: str = "no"
    llt_cos: bool = True

    def __post_init__(self):
        _enforce_scalars(self)
        valid_springkinds = {"image", "dof", "ideal"}
        canon_perpspring = {
            "no": "no",
            "cos": "cos",
            "tan": "tan",
            "costan": "cosTan",
            "dneb": "DNEB",
        }
        if self.spring_kind.lower() not in valid_springkinds:
            msg = (
                f"spring_kind must be one of {valid_springkinds}, "
                f"got {self.spring_kind!r}"
            )
            raise ValueError(msg)
        perp = canon_perpspring.get(self.perpspring.lower())
        if perp is None:
            msg = (
                f"perpspring must be one of {set(canon_perpspring.values())}, "
                f"got {self.perpspring!r}"
            )
            raise ValueError(msg)
        self.perpspring = perp


@dataclass
class RestartSettings:
    gbw_basename: str | None = None
    allxyz: str | None = None

    def __post_init__(self):
        _enforce_scalars(self)
        if self.gbw_basename and self.allxyz:
            msg = "Only one of gbw_basename or allxyz should be provided."
            raise ValueError(msg)


@dataclass
class TSGuessSettings:
    xyz_struct: str | None = None
    pdb_struct: str | None = None
    ts_img: int = -1

    def __post_init__(self):
        _enforce_scalars(self)
        if self.xyz_struct and self.pdb_struct:
            msg = "Only one of xyz_struct or pdb_struct should be provided."
            raise ValueError(msg)


@dataclass
class FixCenterSettings:
    active: bool = True
    remove_extern_force: bool = True

    def __post_init__(self) -> None:
        _enforce_scalars(self)


@dataclass
class NebBlock(OrcaBlock):
    end_xyz: str
    nimgs: int
    convtype: str = "CIONLY"
    printlevel: int = 4
    neb_ts: bool = False
    neb_ci: bool = False
    quatern: str = "ALWAYS"
    climbingimage: bool = True
    check_scf_conv: bool = True
    preopt: bool = False
    nsteps_foundintermediate: int = 30
    abortif_foundintermediate: bool = False
    npts_interpol: int = 10
    interpolation: str = "IDPP"
    tangent: str = "IMPROVED"

    lbfgs_settings: LBFGSSettings = field(default_factory=LBFGSSettings)
    fire_settings: FIRESettings = field(default_factory=FIRESettings)
    reparam_settings: ReparamSettings = field(default_factory=ReparamSettings)
    idpp_settings: IDPPSettings = field(default_factory=IDPPSettings)
    zoom_settings: ZoomSettings = field(default_factory=ZoomSettings)
    optim_settings: OptimSettings = field(default_factory=OptimSettings)
    convtol_settings: ConvTolSettings = field(default_factory=ConvTolSettings)
    free_end_settings: FreeEndSettings = field(default_factory=FreeEndSettings)
    spring_settings: SpringSettings = field(default_factory=SpringSettings)
    restart_settings: RestartSettings = field(default_factory=RestartSettings)
    tsguess_settings: TSGuessSettings = field(default_factory=TSGuessSettings)
    fix_center_settings: FixCenterSettings = field(default_factory=FixCenterSettings)

    def __post_init__(self):
        _enforce_scalars(self)
        valid_convtypes = {"all", "cionly"}
        valid_quaterns = {"no", "startonly", "always"}
        valid_tangents = {"improved", "original"}
        valid_interpolations = {"IDPP", "LINEAR", "XTB1TS", "XTB1", "XTB2TS", "XTB2"}
        if self.convtype.lower() not in valid_convtypes:
            msg = (
                f"Convergence type must be one of {valid_convtypes}, "
                f"got {self.convtype!r}"
            )
            raise ValueError(msg)
        if self.quatern.lower() not in valid_quaterns:
            msg = f"quatern must be one of {valid_quaterns}, got {self.quatern!r}"
            raise ValueError(msg)
        if self.tangent.lower() not in valid_tangents:
            msg = f"tangent must be one of {valid_tangents}, got {self.tangent!r}"
            raise ValueError(msg)
        if self.interpolation.upper() not in valid_interpolations:
            msg = (
                f"interpolation must be one of {valid_interpolations}, "
                f"got {self.interpolation!r}"
            )
            raise ValueError(msg)

    def block_type(self) -> BlockType:
        return BlockType.NEB


@dataclass
class OrcaConfig:
    kwlines: str
    coords: Coords
    blocks: dict[BlockType, OrcaBlock] = field(default_factory=dict)
    extra_blocks: dict[str, str] = field(default_factory=dict)

    def add_block(self, block: OrcaBlock):
        self.blocks[block.block_type()] = block


# @dataclass
# class OrcaConfig:
#     coords: Coords
#     kwlines: List[KWLine] = None
#     orca_geom: Optional[OrcaGeom] = None
