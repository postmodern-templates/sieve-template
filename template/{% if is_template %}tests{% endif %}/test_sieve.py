"""Checks the Sieve settings and starter script that Standard projects get."""

import tomllib
from pathlib import Path

import pytest
from conftest import RENDERABLE_ANSWERS, _render

STANDARD_ANSWERS = [
    a for a in RENDERABLE_ANSWERS if a.get("project_type", "Standard") == "Standard"
]
TEMPLATE_ANSWERS = [
    a for a in RENDERABLE_ANSWERS if a.get("project_type") == "Template"
]

THUNDERMAIL = {"host": "mail.thundermail.com", "port": 4190, "tls": "implicit"}


def _expected_server(answers: dict) -> dict:
    if answers.get("email_provider", "Thundermail") == "Thundermail":
        return THUNDERMAIL
    return {
        "host": answers["sieve_host"],
        "port": answers.get("sieve_port", 4190),
        "tls": "implicit" if answers.get("sieve_tls") == "Implicit TLS" else "starttls",
    }


@pytest.mark.parametrize("answers", STANDARD_ANSWERS, ids=lambda a: a["id"])
def test_sieve_settings_match_answers(template_source, tmp_path: Path, answers):
    """.config/sieve.toml has to name the chosen server and an existing script."""
    dest = tmp_path / "out"
    _render(template_source, dest, answers)
    settings = tomllib.loads(
        (dest / ".config" / "sieve.toml").read_text(encoding="utf-8")
    )
    assert settings["server"] == _expected_server(answers)  # noqa: S101
    scripts = dest / settings["scripts"]["directory"]
    assert (scripts / f"{settings['scripts']['active']}.sieve").is_file()  # noqa: S101


@pytest.mark.parametrize("answers", TEMPLATE_ANSWERS, ids=lambda a: a["id"])
def test_template_projects_get_no_sieve_files(template_source, tmp_path: Path, answers):
    """A Template project deploys no Sieve scripts of its own."""
    dest = tmp_path / "out"
    _render(template_source, dest, answers)
    assert not (dest / ".config" / "sieve.toml").exists()  # noqa: S101
    assert not list(dest.glob("**/*.sieve"))  # noqa: S101
