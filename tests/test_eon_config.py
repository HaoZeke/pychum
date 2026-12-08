"""Tests for eOn INI config dataclasses and renderer (write_movies support)."""

from __future__ import annotations

import configparser

import pytest

from pychum.engine.eon import (
    EonConfig,
    EonConfigRenderer,
    EonDebugConfig,
    EonMainConfig,
    EonPotentialConfig,
)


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
