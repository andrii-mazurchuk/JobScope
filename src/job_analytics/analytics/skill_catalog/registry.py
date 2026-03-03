from __future__ import annotations

from typing import Dict

from .base import SkillCatalog
from .software_engineering import SOFTWARE_ENGINEERING
from .data_engineering import DATA_ENGINEERING


CATALOGS: Dict[str, SkillCatalog] = {
    SOFTWARE_ENGINEERING.name: SOFTWARE_ENGINEERING,
    DATA_ENGINEERING.name: DATA_ENGINEERING,
}


def get_catalog(name: str) -> SkillCatalog:
    try:
        return CATALOGS[name]
    except KeyError:
        raise ValueError(
            f"Unknown skill catalog '{name}'. "
            f"Available: {list(CATALOGS.keys())}"
        )