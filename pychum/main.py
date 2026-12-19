from pathlib import Path


def render_orca(toml_path: Path) -> str:
    """Library function to render ORCA input from a TOML file."""
    from pychum.engine.orca._renderer import OrcaInputRenderer
    from pychum.engine.orca.config_loader import ConfigLoader

    config_loader = ConfigLoader(toml_path)
    config = config_loader.load_config()
    renderer = OrcaInputRenderer(config)
    return renderer.render("base.jinja")


def render_nwchem(  # noqa: PLR0917
    pos_file: Path,
    settings_path: Path,
    socket_address: str,
    unix_mode: bool,  # noqa: FBT001
    mem_in_gb: int,
    real_atoms: bool = False,  # noqa: FBT001, FBT002
) -> str:
    """Library function to render NWChem input."""
    from ase.io import read as ase_read
    from ase.units import Bohr

    from pychum.engine.eon import NWChemAtom, NWChemRenderer, NWChemSocketConfig

    atoms = ase_read(pos_file)
    if isinstance(atoms, list):
        if not atoms:
            msg = f"No structures in {pos_file}"
            raise ValueError(msg)
        atoms = atoms[-1]
    if atoms is None:
        msg = f"No structures in {pos_file}"
        raise ValueError(msg)
    if real_atoms:
        # ASE Cartesian positions are Angstrom. The socket template declares
        # `geometry units bohr` because the i-PI frame is in bohr.
        angstrom_to_bohr = 1.0 / float(Bohr)
        nw_atoms = [
            NWChemAtom(
                symbol=atom.symbol,
                x=float(atom.x) * angstrom_to_bohr,
                y=float(atom.y) * angstrom_to_bohr,
                z=float(atom.z) * angstrom_to_bohr,
            )
            for atom in atoms
        ]
    else:
        nw_atoms = [
            # Positions are overwritten by eOn on the first socket frame, so
            # they only need to be distinct.
            NWChemAtom(symbol=atom.symbol, x=0.0, y=0.0, z=float(i))
            for i, atom in enumerate(atoms)
        ]

    nw_config = NWChemSocketConfig(
        atoms=nw_atoms,
        settings_path=settings_path,
        socket_address=socket_address,
        unix_mode=unix_mode,
        mem_in_gb=mem_in_gb,
    )

    renderer = NWChemRenderer(nw_config)
    return renderer.render("nwchem_socket.jinja")
