from pathlib import Path

import pytest

from job_analytics.config import load_config


def test_load_config_ok():
    cfg = load_config(Path("tests/fixtures/config.yaml"))
    assert cfg.search.location == "Poland"
    assert cfg.search.results_wanted == 10
    assert cfg.search.is_remote is True
    assert cfg.titles == ["Software Engineer"]
    assert cfg.output.raw_format == "csv"
    assert "skills" in cfg.analytics.enabled
    assert cfg.analytics.modules["skills"]["top_n"] == 10


def test_load_config_missing_titles_raises(tmp_path: Path):
    p = tmp_path / "bad.yaml"
    p.write_text(
        """
search:
  site_name: ["indeed"]
  location: "Poland"
  results_wanted: 10
  hours_old: 24
  is_remote: true
output:
  data_dir: "data"
analytics:
  enabled: ["skills"]
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(ValueError) as e:
        load_config(p)

    assert "titles" in str(e.value)