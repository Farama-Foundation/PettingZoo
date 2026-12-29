"""Tests for the PettingZoo registry (register/make/spec)."""

import pytest

from pettingzoo.env_registry.exceptions import (
    FailedToImport,
    NameNotFound,
    NamespaceNotFound,
    PettingZooRegistryError,
    VersionNotFound,
)
from pettingzoo.env_registry.helpers import _get_env_id, find_spec
from pettingzoo.env_registry.registration import (
    EnvSpec,
    aec_registry,
    make,
    parallel_registry,
    register,
    spec,
)
from pettingzoo.env_registry.spec import _normalize_env_id, _parse_env_id
from pettingzoo.utils.env import AECEnv, ParallelEnv


class TestParseEnvId:
    def test_simple_name_with_version(self):
        ns, name, version = _parse_env_id("CartPole-v1")
        assert ns is None
        assert name == "CartPole"
        assert version == 1

    def test_namespaced_with_version(self):
        ns, name, version = _parse_env_id("classic/rps-v2")
        assert ns == "classic"
        assert name == "rps"
        assert version == 2

    def test_no_version(self):
        ns, name, version = _parse_env_id("classic/rps")
        assert ns == "classic"
        assert name == "rps"
        assert version is None

    def test_underscore_in_name(self):
        ns, name, version = _parse_env_id("atari/space_invaders-v2")
        assert ns == "atari"
        assert name == "space_invaders"
        assert version == 2

    def test_pettingzoo_version_suffix_alias(self):
        ns, name, version = _parse_env_id("atari/space_invaders_v2")
        assert ns == "atari"
        assert name == "space_invaders"
        assert version == 2

    def test_no_namespace_no_version(self):
        ns, name, version = _parse_env_id("MyEnv")
        assert ns is None
        assert name == "MyEnv"
        assert version is None


class TestGetEnvId:
    def test_full(self):
        assert _get_env_id("classic", "rps", 2) == "classic/rps-v2"

    def test_no_namespace(self):
        assert _get_env_id(None, "rps", 2) == "rps-v2"

    def test_no_version(self):
        assert _get_env_id("classic", "rps", None) == "classic/rps"


class TestNormalizeEnvId:
    def test_pettingzoo_suffix_to_gymnasium_suffix(self):
        assert _normalize_env_id("classic/rps_v2") == "classic/rps-v2"

    def test_internal_underscore_in_name_is_preserved(self):
        assert (
            _normalize_env_id("classic/texas_holdem_no_limit_v7")
            == "classic/texas_holdem_no_limit-v7"
        )

    def test_non_version_suffix_is_preserved(self):
        assert _normalize_env_id("test_ns/My_v2_CustomEnv") == "test_ns/My_v2_CustomEnv"


class TestEnvSpec:
    def test_post_init_parsing(self):
        s = EnvSpec(id="classic/rps-v2", entry_point="some.module:func")
        assert s.namespace == "classic"
        assert s.name == "rps"
        assert s.version == 2


class TestRegister:
    def test_register_aec(self):
        register("aec", "test_ns/TestEnv-v0", entry_point="fake.module:env")
        assert "test_ns/TestEnv-v0" in aec_registry
        # cleanup
        del aec_registry["test_ns/TestEnv-v0"]

    def test_register_parallel(self):
        register(
            "parallel", "test_ns/TestEnv-v0", entry_point="fake.module:parallel_env"
        )
        assert "test_ns/TestEnv-v0" in parallel_registry
        del parallel_registry["test_ns/TestEnv-v0"]

    def test_register_warns_on_override(self):
        register("aec", "test_ns/Override-v0", entry_point="a:b")
        with pytest.warns(UserWarning, match="Overriding"):
            register("aec", "test_ns/Override-v0", entry_point="c:d")
        del aec_registry["test_ns/Override-v0"]

    def test_register_with_kwargs(self):
        register("aec", "test_ns/KW-v1", entry_point="a:b", kwargs={"x": 1})
        assert aec_registry["test_ns/KW-v1"].kwargs == {"x": 1}
        del aec_registry["test_ns/KW-v1"]

    def test_register_normalizes_pettingzoo_version_suffix(self):
        register("aec", "test_ns/NormalizeMe_v2", entry_point="a:b")
        assert "test_ns/NormalizeMe-v2" in aec_registry
        assert "test_ns/NormalizeMe_v2" not in aec_registry
        registered_spec = aec_registry["test_ns/NormalizeMe-v2"]
        assert registered_spec.id == "test_ns/NormalizeMe-v2"
        assert registered_spec.name == "NormalizeMe"
        assert registered_spec.version == 2
        del aec_registry["test_ns/NormalizeMe-v2"]


class TestVersionResolution:
    def setup_method(self):
        register("aec", "test_ns/VersionedEnv-v1", entry_point="a:b")
        register("aec", "test_ns/VersionedEnv-v3", entry_point="a:b")
        register("aec", "test_ns/VersionedEnv-v2", entry_point="a:b")

    def teardown_method(self):
        for v in (1, 2, 3):
            aec_registry.pop(f"test_ns/VersionedEnv-v{v}", None)

    def test_resolves_to_highest(self):
        s = find_spec(aec_registry, "test_ns/VersionedEnv")
        assert s.version == 3

    def test_explicit_version(self):
        s = find_spec(aec_registry, "test_ns/VersionedEnv-v1")
        assert s.version == 1

    def test_explicit_pettingzoo_version_suffix_alias(self):
        s = find_spec(aec_registry, "test_ns/VersionedEnv_v1")
        assert s.id == "test_ns/VersionedEnv-v1"
        assert s.version == 1


class TestErrors:
    def test_name_not_found(self):
        with pytest.raises(NameNotFound):
            find_spec(aec_registry, "classic/NonexistentEnv-v0")

    def test_namespace_not_found(self):
        with pytest.raises(NamespaceNotFound):
            find_spec(aec_registry, "bogus_ns_xyz/SomeEnv-v1")

    def test_version_not_found(self):
        register("aec", "test_ns/VerErr-v1", entry_point="a:b")
        with pytest.raises(VersionNotFound):
            find_spec(aec_registry, "test_ns/VerErr-v99")
        del aec_registry["test_ns/VerErr-v1"]


class TestSpec:
    def test_spec_lookup(self):
        register("parallel", "test_ns/SpecTest-v0", entry_point="a:b")
        s = spec("parallel", "test_ns/SpecTest-v0")
        assert s.id == "test_ns/SpecTest-v0"
        del parallel_registry["test_ns/SpecTest-v0"]


class TestBuiltInRegistryIds:
    def test_builtin_canonical_id_uses_gymnasium_suffix(self):
        s = spec("aec", "butterfly/pistonball-v7")
        assert s.id == "butterfly/pistonball-v7"
        assert s.name == "pistonball"
        assert s.version == 7

    def test_builtin_pettingzoo_suffix_alias_resolves(self):
        s = spec("aec", "butterfly/pistonball_v7")
        assert s.id == "butterfly/pistonball-v7"
        assert s.name == "pistonball"
        assert s.version == 7

    def test_builtin_unversioned_resolves_latest(self):
        s = spec("aec", "butterfly/pistonball")
        assert s.id == "butterfly/pistonball-v7"
        assert s.name == "pistonball"
        assert s.version == 7


class TestHelperEdgeCases:
    def test_unversioned_exact_match(self):
        register("aec", "test_ns/Unversioned", entry_point="a:b")
        s = find_spec(aec_registry, "test_ns/Unversioned")
        assert s.id == "test_ns/Unversioned"
        assert s.version is None
        del aec_registry["test_ns/Unversioned"]

    def test_unversioned_namespace_not_found(self):
        with pytest.raises(NamespaceNotFound):
            find_spec(aec_registry, "totally_bogus_ns/SomeEnv")

    def test_unversioned_name_not_found_no_namespace(self):
        with pytest.raises(NameNotFound):
            find_spec(aec_registry, "CompletelyUnknownEnv")


class TestSpecModule:
    def test_malformed_env_id(self):
        with pytest.raises(PettingZooRegistryError):
            _parse_env_id("")  # type: ignore[arg-type]

    def test_load_env_creator_none(self):
        from pettingzoo.env_registry.spec import _load_env_creator

        with pytest.raises(PettingZooRegistryError, match="must not be None"):
            _load_env_creator(None)

    def test_load_env_creator_string_success(self):
        from pettingzoo.env_registry.spec import _load_env_creator

        creator = _load_env_creator("pettingzoo.env_registry.spec:_parse_env_id")
        assert callable(creator)

    def test_load_env_creator_non_callable(self):
        from pettingzoo.env_registry.spec import _load_env_creator

        with pytest.raises(PettingZooRegistryError, match="non-callable"):
            _load_env_creator("pettingzoo.env_registry:_atari_envs")

    def test_envspec_make_method(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self, val=0):
                self.val = val

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        s = EnvSpec(id="test_ns/Direct-v0", entry_point=FakeAEC, kwargs={"val": 7})
        env = s.make()
        assert isinstance(env, AECEnv)
        assert env.val == 7

    def test_envspec_make_with_max_cycles(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self, max_cycles=10):
                self.max_cycles = max_cycles

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        s = EnvSpec(id="test_ns/MC-v0", entry_point=FakeAEC, max_cycles=42)
        env = s.make()
        assert env.max_cycles == 42


class TestRegistrationEdgeCases:
    def test_invalid_env_type(self):
        from pettingzoo.env_registry.registration import _get_registry

        with pytest.raises(ValueError, match="Invalid env_type"):
            _get_registry("invalid")  # type: ignore[arg-type]

    def test_make_with_envspec_directly(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self):
                pass

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        s = EnvSpec(id="test_ns/DirectMake-v0", entry_point=FakeAEC)
        env = make("aec", s)
        assert isinstance(env, AECEnv)

    def test_make_max_cycles_override(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self, max_cycles=10):
                self.max_cycles = max_cycles

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        register("aec", "test_ns/MCOverride-v0", entry_point=FakeAEC, max_cycles=20)
        env = make("aec", "test_ns/MCOverride-v0", max_cycles=5)
        assert env.max_cycles == 5
        del aec_registry["test_ns/MCOverride-v0"]

    def test_make_max_cycles_disable(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self, max_cycles=None):
                self.max_cycles = max_cycles

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        register("aec", "test_ns/MCDisable-v0", entry_point=FakeAEC, max_cycles=20)
        env = make("aec", "test_ns/MCDisable-v0", max_cycles=-1)
        assert env.max_cycles is None
        del aec_registry["test_ns/MCDisable-v0"]

    def test_make_max_cycles_overrides_spec_kwargs(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self, max_cycles=None):
                self.max_cycles = max_cycles

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        s = EnvSpec(
            id="test_ns/MCKwargs-v0", entry_point=FakeAEC, kwargs={"max_cycles": 20}
        )
        assert make("aec", s).max_cycles == 20
        assert make("aec", s, max_cycles=5).max_cycles == 5
        assert make("aec", s, max_cycles=-1).max_cycles is None

    def test_make_failed_import(self):
        register("aec", "test_ns/BadImport-v0", entry_point="nonexistent.module:func")
        with pytest.raises(FailedToImport):
            make("aec", "test_ns/BadImport-v0")
        del aec_registry["test_ns/BadImport-v0"]

    def test_make_type_mismatch_warns(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self):
                pass

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        register("parallel", "test_ns/Mismatch-v0", entry_point=FakeAEC)
        with pytest.warns(UserWarning, match="expected to be an instance of"):
            make("parallel", "test_ns/Mismatch-v0")
        del parallel_registry["test_ns/Mismatch-v0"]

    def test_pprint_registry(self, capsys):
        from pettingzoo.env_registry.registration import pprint_registry

        pprint_registry()
        captured = capsys.readouterr()
        assert "AEC environments:" in captured.out
        assert "Parallel environments:" in captured.out


class TestMake:
    def test_make_with_callable(self):
        class FakeAEC(AECEnv):
            metadata = {"name": "fake"}

            def __init__(self, x=1):
                self.x = x

            def step(self, action):
                pass

            def reset(self, seed=None, options=None):
                pass

            def observe(self, agent):
                pass

            def render(self):
                pass

            def close(self):
                pass

        register("aec", "test_ns/FakeAEC-v0", entry_point=FakeAEC, kwargs={"x": 42})
        env = make("aec", "test_ns/FakeAEC-v0")
        assert isinstance(env, AECEnv)
        assert env.x == 42
        del aec_registry["test_ns/FakeAEC-v0"]

    def test_make_kwargs_override(self):
        class FakeParallel(ParallelEnv):
            metadata = {"name": "fake"}

            def __init__(self, y=0):
                self.y = y

            def step(self, actions):
                pass

            def reset(self, seed=None, options=None):
                pass

            def render(self):
                pass

            def close(self):
                pass

        register(
            "parallel", "test_ns/FakePar-v0", entry_point=FakeParallel, kwargs={"y": 10}
        )
        env = make("parallel", "test_ns/FakePar-v0", y=99)
        assert isinstance(env, ParallelEnv)
        assert env.y == 99
        del parallel_registry["test_ns/FakePar-v0"]


@pytest.mark.filterwarnings("ignore:.*was expected to be an instance of")
@pytest.mark.parametrize(
    "create",
    [
        pytest.param(lambda s, **kwargs: s.make(**kwargs), id="EnvSpec.make"),
        pytest.param(lambda s, **kwargs: make("aec", s, **kwargs), id="make"),
    ],
)
class TestMakeArguments:
    """``EnvSpec.make`` and ``make`` pass the same arguments to the environment."""

    @pytest.mark.parametrize(
        "spec_args, max_cycles, expected",
        [
            ({}, None, {}),
            ({}, -1, {}),
            ({"max_cycles": 20}, None, {"max_cycles": 20}),
            ({"max_cycles": 20}, 5, {"max_cycles": 5}),
            ({"max_cycles": 20}, -1, {}),
            ({"max_cycles": -1}, None, {}),
            ({"kwargs": {"max_cycles": 20}}, None, {"max_cycles": 20}),
            ({"kwargs": {"max_cycles": 20}}, -1, {}),
        ],
    )
    def test_max_cycles(self, create, spec_args, max_cycles, expected):
        s = EnvSpec(id="test_ns/Args-v0", entry_point=lambda **kw: kw, **spec_args)
        assert create(s, max_cycles=max_cycles) == expected

    def test_env_cannot_change_the_defaults_of_the_spec(self, create):
        def entry_point(items):
            items.append(1)
            return items

        s = EnvSpec(
            id="test_ns/Args-v0", entry_point=entry_point, kwargs={"items": [0]}
        )
        assert create(s) == [0, 1]
        assert create(s) == [0, 1]
        assert s.kwargs == {"items": [0]}
