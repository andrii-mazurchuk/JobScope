from typer.testing import CliRunner
from job_analytics.cli import app

runner = CliRunner()


def test_cli_help():
    res = runner.invoke(app, ["--help"])
    assert res.exit_code == 0
    assert "Job analytics pipeline" in res.output