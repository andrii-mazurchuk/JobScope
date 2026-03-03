from __future__ import annotations
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Skill:
    name: str
    aliases: List[str]


@dataclass(frozen=True)
class SkillCatalog:
    name: str
    skills: List[Skill]