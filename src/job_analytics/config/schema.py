from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List


def _expect(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def _expect_type(value: Any, typ: Any, msg: str) -> None:
    if not isinstance(value, typ):
        raise ValueError(msg)


def _as_list_of_str(value: Any, field_name: str) -> List[str]:
    _expect_type(value, list, f"'{field_name}' must be a list of strings")
    for i, x in enumerate(value):
        _expect_type(x, str, f"'{field_name}[{i}]' must be a string")
        _expect(x.strip() != "", f"'{field_name}[{i}]' cannot be empty")
    return value


@dataclass(frozen=True)
class SearchConfig:
    site_name: List[str]
    location: str
    results_wanted: int
    hours_old: int
    is_remote: bool
    proxies: List[str] = field(default_factory=list)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "SearchConfig":
        _expect_type(d, dict, "'search' must be an object (mapping)")

        site_name = _as_list_of_str(d.get("site_name"), "search.site_name")
        location = d.get("location")
        _expect_type(location, str, "'search.location' must be a string")
        _expect(location.strip() != "", "'search.location' cannot be empty")

        results_wanted = d.get("results_wanted")
        _expect_type(results_wanted, int, "'search.results_wanted' must be an int")
        _expect(results_wanted > 0, "'search.results_wanted' must be > 0")

        hours_old = d.get("hours_old")
        _expect_type(hours_old, int, "'search.hours_old' must be an int")
        _expect(hours_old >= 0, "'search.hours_old' must be >= 0")

        is_remote = d.get("is_remote")
        _expect_type(is_remote, bool, "'search.is_remote' must be a bool")

        proxies_val = d.get("proxies", [])
        proxies = _as_list_of_str(proxies_val, "search.proxies") if proxies_val is not None else []
        return SearchConfig(
            site_name=site_name,
            location=location,
            results_wanted=results_wanted,
            hours_old=hours_old,
            is_remote=is_remote,
            proxies=proxies,
        )


@dataclass(frozen=True)
class OutputConfig:
    data_dir: Path
    raw_subdir: str
    processed_subdir: str
    runs_subdir: str
    raw_format: str
    processed_format: str
    per_title_csv: bool

    @staticmethod
    def from_dict(d: Dict[str, Any], *, base_dir: Path) -> "OutputConfig":
        _expect_type(d, dict, "'output' must be an object (mapping)")

        data_dir = d.get("data_dir")
        _expect_type(data_dir, str, "'output.data_dir' must be a string")
        _expect(data_dir.strip() != "", "'output.data_dir' cannot be empty")
        data_dir_path = (base_dir / data_dir).resolve()

        raw_subdir = d.get("raw_subdir", "raw")
        processed_subdir = d.get("processed_subdir", "processed")
        runs_subdir = d.get("runs_subdir", "runs")

        for name, val in [
            ("output.raw_subdir", raw_subdir),
            ("output.processed_subdir", processed_subdir),
            ("output.runs_subdir", runs_subdir),
        ]:
            _expect_type(val, str, f"'{name}' must be a string")
            _expect(val.strip() != "", f"'{name}' cannot be empty")

        raw_format = d.get("raw_format", "csv")
        processed_format = d.get("processed_format", "csv")
        _expect_type(raw_format, str, "'output.raw_format' must be a string")
        _expect_type(processed_format, str, "'output.processed_format' must be a string")

        allowed = {"csv", "parquet"}
        _expect(raw_format in allowed, f"'output.raw_format' must be one of {sorted(allowed)}")
        _expect(processed_format in allowed, f"'output.processed_format' must be one of {sorted(allowed)}")

        per_title_csv = d.get("per_title_csv", False)
        _expect_type(per_title_csv, bool, "'output.per_title_csv' must be a bool")

        return OutputConfig(
            data_dir=data_dir_path,
            raw_subdir=raw_subdir,
            processed_subdir=processed_subdir,
            runs_subdir=runs_subdir,
            raw_format=raw_format,
            processed_format=processed_format,
            per_title_csv=per_title_csv,
        )


@dataclass(frozen=True)
class AnalyticsConfig:
    enabled: List[str]
    modules: Dict[str, Dict[str, Any]]

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "AnalyticsConfig":
        _expect_type(d, dict, "'analytics' must be an object (mapping)")

        enabled = _as_list_of_str(d.get("enabled", []), "analytics.enabled")
        modules = d.get("modules", {})
        _expect_type(modules, dict, "'analytics.modules' must be an object (mapping)")

        for k, v in modules.items():
            _expect_type(k, str, "All keys in 'analytics.modules' must be strings")
            _expect_type(v, dict, f"'analytics.modules.{k}' must be an object (mapping)")

        return AnalyticsConfig(enabled=enabled, modules=modules)


@dataclass(frozen=True)
class Config:
    # meta
    config_path: Path
    base_dir: Path

    # sections
    search: SearchConfig
    titles: List[str]
    output: OutputConfig
    analytics: AnalyticsConfig

    @staticmethod
    def from_dict(d: Dict[str, Any], *, config_path: Path) -> "Config":
        _expect_type(d, dict, "Config root must be an object (mapping)")

        base_dir = config_path.parent.resolve()

        search = SearchConfig.from_dict(d.get("search", {}))

        titles = d.get("titles")
        titles = _as_list_of_str(titles, "titles")
        _expect(len(titles) > 0, "'titles' must contain at least one title")

        output = OutputConfig.from_dict(d.get("output", {}), base_dir=base_dir)
        analytics = AnalyticsConfig.from_dict(d.get("analytics", {}))

        return Config(
            config_path=config_path.resolve(),
            base_dir=base_dir,
            search=search,
            titles=titles,
            output=output,
            analytics=analytics,
        )