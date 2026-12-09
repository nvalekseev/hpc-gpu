import subprocess
import sys


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "eugpu", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_help_lists_subcommands():
    result = run_cli("--help")
    assert result.returncode == 0
    assert "build" in result.stdout
    assert "check" in result.stdout


def test_unknown_subcommand_fails():
    result = run_cli("nope")
    assert result.returncode != 0


def test_no_subcommand_fails():
    result = run_cli()
    assert result.returncode != 0
