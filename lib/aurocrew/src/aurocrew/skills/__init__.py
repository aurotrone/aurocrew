"""Agent Skills standard implementation for aurocrew.

Provides filesystem-based skill packaging with progressive disclosure, plus
the registry-backed Skills Repository (`@org/name` refs, global cache,
downloads).
"""

from aurocrew.skills.cache import SkillCacheManager
from aurocrew.skills.loader import (
    activate_skill,
    discover_skills,
    load_skill,
    load_skills,
)
from aurocrew.skills.models import Skill, SkillFrontmatter
from aurocrew.skills.parser import SkillParseError
from aurocrew.skills.registry import (
    SkillRef,
    is_registry_ref,
    parse_registry_ref,
    parse_skill_ref,
    resolve_registry_ref,
)


__all__ = [
    "Skill",
    "SkillCacheManager",
    "SkillFrontmatter",
    "SkillParseError",
    "SkillRef",
    "activate_skill",
    "discover_skills",
    "is_registry_ref",
    "load_skill",
    "load_skills",
    "parse_registry_ref",
    "parse_skill_ref",
    "resolve_registry_ref",
]
