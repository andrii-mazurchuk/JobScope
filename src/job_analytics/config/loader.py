from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

import yaml

from .defaults import DEFAULT_CONFIG
from .schema import Config


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively merge override into base.
    - dicts merge recursively
    - other types replace
    """
    out = dict(base)
    for k, v in override.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _expand_env_vars(obj: Any) -> Any:
    """
    Expand ${VAR} / $VAR in strings recursively in dict/list structures.
    """
    if isinstance(obj, str):
        return os.path.expandvars(obj)
    if isinstance(obj, list):
        return [_expand_env_vars(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _expand_env_vars(v) for k, v in obj.items()}
    return obj


def load_config(path: str | Path) -> Config:
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("Config YAML root must be a mapping/object")

    # expand env vars in user config first
    raw = _expand_env_vars(raw)

    merged = _deep_merge(DEFAULT_CONFIG, raw)
    # expand env vars again in merged in case defaults contain vars in future
    merged = _expand_env_vars(merged)

    return Config.from_dict(merged, config_path=config_path)