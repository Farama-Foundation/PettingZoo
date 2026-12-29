"""Checks that the documentation of the environments matches the registry."""

import re
from importlib.util import find_spec
from pathlib import Path

import pytest

from pettingzoo.env_registry.registration import aec_registry, parallel_registry


@pytest.mark.parametrize("env_id", sorted(aec_registry))
def test_documented_parallel_api_support(env_id):
    entry_point = aec_registry[env_id].entry_point
    assert isinstance(entry_point, str)
    # The file is only read, so the dependencies of the env are not needed.
    module = find_spec(entry_point.split(":")[0])
    assert module is not None and module.origin is not None
    source = Path(module.origin).read_text(encoding="utf-8")

    row = re.search(r"^\| Parallel API +\| (Yes|No) +\|$", source, re.MULTILINE)
    assert row is not None, "The Parallel API row is missing from the table"
    assert (row[1] == "Yes") == (env_id in parallel_registry)
