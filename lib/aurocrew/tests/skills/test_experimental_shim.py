"""The old experimental namespace must keep re-exporting the public names."""


def test_experimental_namespace_reexports_public_names():
    from aurocrew.experimental import skills as experimental_skills
    from aurocrew.skills.cache import SkillCacheManager
    from aurocrew.skills.registry import (
        is_registry_ref,
        parse_registry_ref,
        resolve_registry_ref,
    )

    assert experimental_skills.SkillCacheManager is SkillCacheManager
    assert experimental_skills.is_registry_ref is is_registry_ref
    assert experimental_skills.parse_registry_ref is parse_registry_ref
    assert experimental_skills.resolve_registry_ref is resolve_registry_ref


def test_experimental_submodule_imports_alias_real_modules():
    """Old submodule import style must resolve to the aurocrew.skills modules."""
    import importlib

    from aurocrew.experimental.skills import cache as shim_cache
    from aurocrew.experimental.skills import events as shim_events
    from aurocrew.experimental.skills import registry as shim_registry
    from aurocrew.experimental.skills.cache import SkillCacheManager
    from aurocrew.experimental.skills.registry import resolve_registry_ref
    from aurocrew.skills import cache as real_cache
    from aurocrew.skills import events as real_events
    from aurocrew.skills import registry as real_registry

    assert shim_cache is real_cache
    assert shim_events is real_events
    assert shim_registry is real_registry
    assert SkillCacheManager is real_cache.SkillCacheManager
    assert resolve_registry_ref is real_registry.resolve_registry_ref
    # Dotted-path import resolves through sys.modules to the same module.
    assert (
        importlib.import_module("aurocrew.experimental.skills.registry")
        is real_registry
    )
