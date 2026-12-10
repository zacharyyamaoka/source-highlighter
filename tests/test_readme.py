"""The README's quick start is run, not trusted: it is the first thing anyone copies (package standard)."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
README = REPO / "README.md"


def test_quickstart_runs(capsys, monkeypatch):
    monkeypatch.chdir(REPO)  # its paths are written as a reader in a checkout types them
    monkeypatch.setenv("SOURCE_HIGHLIGHTER_BACKEND", "none")
    section = README.read_text(encoding="utf-8").split("[start:quickstart]")[1].split("[end:quickstart]")[0]
    code = re.search(r"```python\n(.*?)```", section, re.S).group(1)
    exec(compile(code, "README quick start", "exec"), {})
    assert capsys.readouterr().out.strip(), "the quick start should print what it shows"
