import pytest

from pettingzoo import classic
from pettingzoo.utils.deprecated_module import (
    DeprecatedEnv,
    RemovedEnv,
    deprecated_handler,
)


def test_removed_env_raises_with_guidance():
    """Removed envs point the user somewhere, rather than looking like a typo."""
    with pytest.raises(RemovedEnv, match="gin_rummy was removed"):
        _ = classic.gin_rummy_v5


def test_unknown_env_raises_attribute_error():
    """An env that never existed under this module is a plain AttributeError."""
    with pytest.raises(AttributeError, match="cannot import name"):
        _ = classic.knights_archers_zombies_v12


def test_getattr_default_still_works():
    """Errors must stay AttributeErrors so getattr() defaults keep working."""
    assert getattr(classic, "not_an_env", "default") == "default"


@pytest.mark.parametrize(
    "name, old_version, new_version",
    [
        ("tictactoe", 2, 4),
        ("tictactoe", 3, 4),
        ("connect_four", 3, 4),
        ("go", 5, 6),
        ("leduc_holdem", 4, 5),
        ("texas_holdem", 4, 5),
        ("texas_holdem_no_limit", 6, 7),
    ],
)
def test_outdated_version_still_deprecated(name, old_version, new_version):
    """Superseded versions keep their existing 'use the newer one' behavior."""
    with pytest.raises(DeprecatedEnv, match=f"use {name}_v{new_version} instead"):
        getattr(classic, f"{name}_v{old_version}").env()


def test_unknown_env_with_version_separator_in_its_name():
    """Only the last "_v" separates the name from the version."""
    assert not hasattr(classic, "cops_vs_robbers_v1")


def test_module_with_version_separator_in_its_name(tmp_path):
    """Such an env can be deprecated, and does not break the lookup of others."""
    (tmp_path / "cops_vs_robbers_v2.py").touch()

    old_env = deprecated_handler("cops_vs_robbers_v1", [str(tmp_path)], "pettingzoo")
    with pytest.raises(DeprecatedEnv, match="use cops_vs_robbers_v2 instead"):
        old_env.env()

    with pytest.raises(AttributeError, match="cannot import name"):
        deprecated_handler("other_v1", [str(tmp_path)], "pettingzoo")
