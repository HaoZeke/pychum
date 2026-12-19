import sys
import warnings
from pathlib import Path

from pychum.engine.orca.config_loader import ConfigLoader


def test_units_deprecated():
    sys.modules.pop("pychum.units", None)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        import pychum.units as u

        assert any(issubclass(item.category, DeprecationWarning) for item in caught)
        assert u.ureg is None
        assert u.Q_ is None


def test_config_loader_toml():
    for path in Path("tests").rglob("*.toml"):
        loader = ConfigLoader(str(path))
        assert loader.load_config() is not None
        # pop() of nested NEB tables must not destroy a second load.
        assert loader.load_config() is not None
