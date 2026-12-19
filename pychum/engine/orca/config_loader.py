import tomllib
from pathlib import Path

from pychum.engine.orca._dataclasses import (
    Atom,
    ConvTolSettings,
    Coords,
    FIRESettings,
    FixCenterSettings,
    FreeEndSettings,
    GeomBlock,
    GeomScan,
    IDPPSettings,
    LBFGSSettings,
    NebBlock,
    OptimSettings,
    OrcaConfig,
    ReparamSettings,
    RestartSettings,
    SpringSettings,
    TSGuessSettings,
    ZoomSettings,
)


class ConfigLoader:
    def __init__(self, file_path):
        self.file_path = file_path
        with Path(file_path).open("rb") as fh:
            self.data = tomllib.load(fh)

    def load_neb_block(self, data):
        return NebBlock(**data)

    def load_config(self):
        # Create instances of data classes based on the TOML data.
        # Optional [units.*] tables in fixtures are documentation-only tags
        # (inp/out strings). pychum does not own suite unit conversion;
        # that lives in chemparseplot.units when needed.
        orca = self.data.get("orca")
        if not isinstance(orca, dict):
            msg = "TOML is missing an [orca] table"
            raise ValueError(msg)
        kwlines = orca.get("kwlines")
        if not isinstance(kwlines, str):
            msg = "[orca].kwlines must be a string"
            raise ValueError(msg)
        coords_raw = self.data.get("coords") or {}
        if not isinstance(coords_raw, dict):
            msg = "[coords] must be a table"
            raise ValueError(msg)
        filedat = coords_raw.get("filedat", "")
        if filedat is None:
            filedat = ""
        atoms = [Atom(**atom) for atom in coords_raw.get("atoms", [])]
        coords = Coords(
            charge=coords_raw.get("charge", 0),
            multiplicity=coords_raw.get("multiplicity", 1),
            fmt=coords_raw.get("fmt", "xyz"),
            filedat=filedat,
            atoms=atoms,
        )

        # Load extra blocks if they exist
        extra_blocks = orca.get("extra_blocks", {})
        if not isinstance(extra_blocks, dict) or any(
            not isinstance(name, str) or not isinstance(body, str)
            for name, body in extra_blocks.items()
        ):
            msg = "[orca].extra_blocks must map names to strings"
            raise ValueError(msg)
        # Dictionary to store loaded blocks
        blocks = {}

        if "orca" in self.data and "geom" in self.data["orca"]:
            geom_data = self.data["orca"]["geom"]
            bonds = [GeomScan(**bond) for bond in geom_data.get("bonds", [])]
            dihedrals = [
                GeomScan(**dihedral) for dihedral in geom_data.get("dihedrals", [])
            ]
            angles = [GeomScan(**angle) for angle in geom_data.get("angles", [])]
            blocks["geom"] = GeomBlock(bonds=bonds, dihedrals=dihedrals, angles=angles)

        if "orca" in self.data and "neb" in self.data["orca"]:
            neb_data = dict(self.data["orca"]["neb"])
            neb_block_args = {}
            # Unconditionally added, via defaults if not in TOML
            if "optim" in neb_data:
                neb_block_args["optim_settings"] = OptimSettings(**neb_data.pop("optim"))
            if "lbfgs" in neb_data:
                neb_block_args["lbfgs_settings"] = LBFGSSettings(**neb_data.pop("lbfgs"))
            if "fire" in neb_data:
                neb_block_args["fire_settings"] = FIRESettings(**neb_data.pop("fire"))
            if "idpp" in neb_data:
                neb_block_args["idpp_settings"] = IDPPSettings(**neb_data.pop("idpp"))
            if "zoom" in neb_data:
                neb_block_args["zoom_settings"] = ZoomSettings(**neb_data.pop("zoom"))
            if "reparam" in neb_data:
                neb_block_args["reparam_settings"] = ReparamSettings(
                    **neb_data.pop("reparam")
                )
            if "convtol" in neb_data:
                neb_block_args["convtol_settings"] = ConvTolSettings(
                    **neb_data.pop("convtol")
                )
            if "free_end" in neb_data:
                neb_block_args["free_end_settings"] = FreeEndSettings(
                    **neb_data.pop("free_end")
                )
            if "spring" in neb_data:
                neb_block_args["spring_settings"] = SpringSettings(
                    **neb_data.pop("spring")
                )
            if "fix_center" in neb_data:
                neb_block_args["fix_center_settings"] = FixCenterSettings(
                    **neb_data.pop("fix_center")
                )
            # Not added if not present in the TOML
            if "restart" in neb_data:
                neb_block_args["restart_settings"] = RestartSettings(
                    **neb_data.pop("restart")
                )
            if "tsguess" in neb_data:
                neb_block_args["tsguess_settings"] = TSGuessSettings(
                    **neb_data.pop("tsguess")
                )
            neb_block_args = {**neb_data, **neb_block_args}

            blocks["neb"] = NebBlock(**neb_block_args)

        return OrcaConfig(
            kwlines=kwlines, coords=coords, blocks=blocks, extra_blocks=extra_blocks
        )
