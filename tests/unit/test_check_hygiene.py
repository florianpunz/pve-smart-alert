# SPDX-License-Identifier: MIT
"""Tests for the repository checks in ``scripts/check_hygiene.py``."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
CHECK = REPOSITORY_ROOT / "scripts" / "check_hygiene.py"
SPDX_LINE = "# SPDX-License-Identifier: MIT\n"


def run_check(root: Path) -> subprocess.CompletedProcess[str]:
    """Run the check against a directory and return the finished process."""
    return subprocess.run(
        [sys.executable, str(CHECK), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_a_clean_tree_passes(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text(f"{SPDX_LINE}value = 1\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("No license identifier is needed here.\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 0
    assert result.stdout == ""


def test_ai_attribution_is_reported(tmp_path: Path) -> None:
    content = f"{SPDX_LINE}# Co-Authored-By: Claude Code <noreply@anthropic.com>\n"
    (tmp_path / "module.py").write_text(content, encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert "module.py:2: AI attribution is not allowed" in result.stdout


def test_a_generated_with_footer_is_reported(tmp_path: Path) -> None:
    content = f"{SPDX_LINE}# Generated with Claude Code\n"
    (tmp_path / "module.py").write_text(content, encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert "AI attribution is not allowed" in result.stdout


def test_a_missing_license_identifier_is_reported(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text("value = 1\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert "missing the SPDX license identifier line" in result.stdout


def test_an_html_source_file_needs_the_license_identifier(tmp_path: Path) -> None:
    (tmp_path / "page.html").write_text("<!doctype html>\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert "missing the SPDX license identifier line" in result.stdout


def test_an_unexpected_license_identifier_is_reported(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text(
        "# SPDX-License-Identifier: AGPL-3.0-or-later\n", encoding="utf-8"
    )

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert "expected the license identifier MIT, found AGPL-3.0-or-later" in result.stdout


def test_the_rule_documents_may_quote_the_forbidden_patterns(tmp_path: Path) -> None:
    (tmp_path / "CLAUDE.md").write_text('No "Generated with Claude Code" line.\n', encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("See CLAUDE.md, rule 4.\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 0


def test_an_unknown_question_identifier_is_reported(tmp_path: Path) -> None:
    unknown = "Q-" + "T1"
    (tmp_path / "OPEN-QUESTIONS.md").write_text("| Q-T2 | still open |\n", encoding="utf-8")
    (tmp_path / "ROADMAP.md").write_text(f"See {unknown}.\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert f"ROADMAP.md:1: question identifier {unknown} is not in OPEN-QUESTIONS.md" in (
        result.stdout
    )


def test_a_known_question_identifier_passes(tmp_path: Path) -> None:
    (tmp_path / "OPEN-QUESTIONS.md").write_text("| Q-T2 | still open |\n", encoding="utf-8")
    (tmp_path / "ROADMAP.md").write_text("See Q-T2.\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 0


def test_an_accepted_adr_may_name_an_answered_question(tmp_path: Path) -> None:
    (tmp_path / "OPEN-QUESTIONS.md").write_text("None.\n", encoding="utf-8")
    adr = tmp_path / "docs" / "adr"
    adr.mkdir(parents=True)
    answered = "Q-" + "T1"
    (adr / "0001-record.md").write_text(f"Answered {answered}.\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 0


def test_a_broken_relative_link_is_reported(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("See [the guide](docs/guide.md).\n", encoding="utf-8")

    result = run_check(tmp_path)

    assert result.returncode == 1
    assert "README.md:1: relative link does not resolve: docs/guide.md" in result.stdout


def test_a_relative_link_with_an_anchor_passes(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("See [the section](#part).\n", encoding="utf-8")
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("Part.\n", encoding="utf-8")
    with (tmp_path / "README.md").open("a", encoding="utf-8") as handle:
        handle.write("See [the guide](docs/guide.md#part).\n")

    result = run_check(tmp_path)

    assert result.returncode == 0
