"""Tests for eOn INI config dataclasses and renderer (write_movies support)."""

from __future__ import annotations

import configparser
import sys

import pytest

from pychum.engine.eon import (
    EonConfig,
    EonConfigRenderer,
    EonDebugConfig,
    EonMainConfig,
    EonPotentialConfig,
)
from pychum.engine.eon import _renderer as renderer_mod


def test_eon_debug_config_defaults():
    cfg = EonConfig()
    assert cfg.debug.write_movies is False
    assert cfg.debug.write_movies_interval == 1
    assert cfg.write_movies is False

    rendered = EonConfigRenderer(cfg).render()
    parser = configparser.ConfigParser()
    parser.read_string(rendered)
    assert parser.getboolean("Debug", "write_movies") is False
    assert parser.getint("Debug", "write_movies_interval") == 1


def test_eon_config_write_movies_via_debug_and_shorthand():
    cfg_nested = EonConfig(
        main=EonMainConfig(job="saddle_search", temperature=300.0, random_seed=7),
        potential=EonPotentialConfig(potential="morse_pt"),
        debug=EonDebugConfig(write_movies=True, write_movies_interval=5),
        extra_sections={
            "Saddle Search": {"method": "min_mode", "min_mode_method": "dimer"},
        },
    )
    rendered = EonConfigRenderer(cfg_nested).render()
    parser = configparser.ConfigParser()
    parser.read_string(rendered)
    assert parser.get("Main", "job") == "saddle_search"
    assert parser.getint("Main", "random_seed") == 7
    assert parser.get("Potential", "potential") == "morse_pt"
    assert parser.getboolean("Debug", "write_movies") is True
    assert parser.getint("Debug", "write_movies_interval") == 5
    assert parser.get("Saddle Search", "method") == "min_mode"

    cfg_short = EonConfig(write_movies=True)
    assert cfg_short.debug.write_movies is True
    assert "write_movies = true" in EonConfigRenderer(cfg_short).render()


def test_eon_debug_config_rejects_nonpositive_interval():
    with pytest.raises(ValueError, match="write_movies_interval"):
        EonDebugConfig(write_movies=True, write_movies_interval=0)


def test_eon_config_without_rgconf_uses_stdlib(monkeypatch):
    monkeypatch.setitem(sys.modules, "rgconf", None)

    assert "rgconf" not in renderer_mod.__dict__
    renderer = EonConfigRenderer(EonConfig())
    rendered = renderer.render()
    parser = configparser.ConfigParser()
    parser.read_string(rendered)
    assert parser.get("Main", "job") == "minimization"
    assert parser.getboolean("Debug", "write_movies") is False
    assert renderer.validate_with_rgconf() is None
    with pytest.raises(ImportError, match=r"pychum\[rgconf\]"):
        renderer.resolve_with_rgconf()


def _require_rgconf():
    """Return rgconf, or skip when its native library is unavailable."""
    rgconf = pytest.importorskip("rgconf")
    try:
        rgconf.resolve_ini_detailed("eonLegacyIni", "", "<rendered>")
    except RuntimeError as exc:
        if "neither rgconf._core nor librgconf_c_abi" in str(exc):
            pytest.skip(str(exc))
        raise
    return rgconf


def test_eon_config_rgconf_round_trip(monkeypatch):
    monkeypatch.setenv("RGCONF_NO_CITE", "1")
    rgconf = _require_rgconf()
    renderer = EonConfigRenderer(
        EonConfig(
            main=EonMainConfig(job="saddle_search", temperature=250.0, random_seed=7),
            potential=EonPotentialConfig(potential="morse_pt"),
            debug=EonDebugConfig(write_movies=True, write_movies_interval=4),
        )
    )
    rendered = renderer.render()
    # eOn keeps [Debug] write_movies. rgconf 0.6.0 has no alias for that
    # spelling and accepts [debug] writeMovies instead. The renderer translates
    # before the call; the raw eOn text is still rejected.
    with pytest.raises(ValueError, match="write_movies"):
        rgconf.resolve_ini_detailed("eonLegacyIni", rendered, "config.ini")
    detailed = renderer.validate_with_rgconf(source="config.ini")
    assert detailed is not None
    assert detailed == renderer.resolve_with_rgconf(source="config.ini")
    direct = rgconf.resolve_ini_detailed(
        "eonLegacyIni", renderer_mod._ini_for_rgconf(rendered), "config.ini"
    )
    assert detailed == direct
    assert "job = saddle_search" in rendered
    assert "potential = morse_pt" in rendered
    assert "write_movies = true" in rendered
    fields = detailed["fields"]
    assert fields["runtime.job"]["status"] == "explicitlySet"
    assert fields["runtime.job"]["value"] == "saddleSearch"
    assert fields["runtime.temperatureK"]["value"] == 250.0
    assert fields["runtime.randomSeed"]["value"] == 7
    assert fields["potential.arm"]["status"] == "explicitlySet"
    assert fields["potential.arm"]["value"] == "morse"
    assert fields["debug.writeMovies"]["status"] == "explicitlySet"
    assert fields["debug.writeMovies"]["value"] is True
    assert fields["debug.writeMoviesInterval"]["value"] == 4


def test_eon_renderer_rejects_ini_injection():
    injected = EonConfig(extra_sections={"Main]\n[Evil": {"job": "minimization"}})
    with pytest.raises(ValueError, match="section"):
        EonConfigRenderer(injected).render()
    duplicate = EonConfig(extra_sections={"Main": {"job": "minimization"}})
    with pytest.raises(ValueError, match="duplicate INI section"):
        EonConfigRenderer(duplicate).render()


def test_resolve_with_rgconf_rejects_unknown_job(monkeypatch):
    monkeypatch.setenv("RGCONF_NO_CITE", "1")
    _require_rgconf()
    renderer = EonConfigRenderer(EonConfig())
    with pytest.raises(ValueError, match="not one of"):
        renderer.resolve_with_rgconf(text="[Main]\njob = not_a_job\n")
