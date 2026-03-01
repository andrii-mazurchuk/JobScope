from job_analytics.pipeline.run import build_context


def test_build_context_creates_run_dir(tmp_path, monkeypatch):
    # Make config point data_dir to tmp via env var expansion
    # We'll create a temp config file with data_dir: "${DATA_DIR}"
    cfg_path = tmp_path / "cfg.yaml"
    cfg_path.write_text(
        """
search:
  site_name: ["indeed"]
  location: "Poland"
  results_wanted: 1
  hours_old: 1
  is_remote: true

titles:
  - "Software Engineer"

output:
  data_dir: "${DATA_DIR}"
  raw_format: "csv"
  processed_format: "csv"

analytics:
  enabled: ["skills"]
  modules:
    skills:
      top_n: 5
""".strip(),
        encoding="utf-8",
    )

    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    ctx = build_context(cfg_path, run_id="TEST")

    assert ctx.paths.run_dir.exists()
    assert (ctx.paths.run_dir / "run.log").exists()