import pandas as pd

from job_analytics.config import load_config
from job_analytics.io.paths import resolve_paths
from job_analytics.scraping.storage import save_run_artifacts


def test_save_run_artifacts(tmp_path):
    # use fixture config, but rewrite data_dir to tmp
    cfg = load_config("tests/fixtures/config.yaml")

    # monkeypatch-like: create a new config with output.data_dir replaced would be best,
    # but to keep stage 3 simple, we just point to a temp folder by editing path string.
    # easiest: craft a minimal dataframe and RunPaths directly based on tmp_path.
    from dataclasses import replace

    cfg2 = replace(cfg, output=replace(cfg.output, data_dir=tmp_path.resolve()))

    run_id = "TEST_RUN"
    paths = resolve_paths(cfg2, run_id)

    df = pd.DataFrame([{"title": "Dev", "company": "A", "location": "PL", "description": "Python", "job_id": "abc"}])
    raw_path = save_run_artifacts(cfg=cfg2, paths=paths, raw_df=df)

    assert raw_path.exists()
    assert (paths.run_dir / "config_used.yaml").exists()
    assert (paths.run_dir / "metadata.json").exists()