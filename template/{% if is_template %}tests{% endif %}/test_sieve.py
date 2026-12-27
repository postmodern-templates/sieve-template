"""Checks the Sieve settings, starter script, and client that Standard projects get.

The client tests import a Standard project's scripts/sieve.py and run it with a
stand-in for sievelib's client, so they need neither the package nor a network.
"""

import importlib.util
import os
import shlex
import subprocess  # noqa: S404 - runs the rendered client, no shell
import sys
import tomllib
from pathlib import Path

import pytest
import yaml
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
    assert not (dest / "scripts" / "sieve.py").exists()  # noqa: S101


@pytest.mark.parametrize("answers", STANDARD_ANSWERS, ids=lambda a: a["id"])
def test_sieve_workflows_wired(template_source, tmp_path: Path, answers):
    """PR Validation checks the scripts, and a push to main deploys them.

    Both read the account, and the secrets reach provision-secrets, or the Key Vault
    step when the project reads them from a vault.
    """
    dest = tmp_path / "out"
    _render(template_source, dest, answers)
    workflows = dest / ".github" / "workflows"
    check_text = (workflows / "test-auto-prvalidation.yml").read_text("utf-8")
    check = yaml.safe_load(check_text)
    deploy_text = (workflows / "sieve-auto-deploy.yml").read_text(encoding="utf-8")
    deploy = yaml.safe_load(deploy_text)
    # PyYAML reads the bare `on` key as True.
    assert "pull_request" in check[True]  # noqa: S101
    assert deploy[True]["push"]["branches"] == ["main"]  # noqa: S101
    assert "workflow_dispatch" in deploy[True]  # noqa: S101
    check_runs = [s.get("run", "") for s in check["jobs"]["tests"]["steps"]]
    assert any(r.startswith("check-sieve ") for r in check_runs)  # noqa: S101
    assert "mise run sieve-check" in check_runs  # noqa: S101
    assert "mise run sieve-deploy" in deploy_text  # noqa: S101
    if answers.get("secrets_store") == "Azure Key Vault":
        assert "SIEVE_PASSWORD\n" in check_text  # noqa: S101
        assert "SIEVE_PASSWORD\n" in deploy_text  # noqa: S101
    else:
        tasks = tomllib.loads((dest / "mise.toml").read_text(encoding="utf-8"))
        run = tasks["tasks"]["provision-secrets"]["run"]
        assert "gh secret set SIEVE_USERNAME" in run  # noqa: S101
        assert "gh secret set SIEVE_PASSWORD" in run  # noqa: S101


@pytest.fixture(scope="module")
def sieve(template_source, tmp_path_factory):
    """Import scripts/sieve.py from a rendered Standard project.

    Returns:
        The module, and the project's root.

    """
    dest = tmp_path_factory.mktemp("sieve") / "out"
    _render(template_source, dest, STANDARD_ANSWERS[0])
    spec = importlib.util.spec_from_file_location(
        "sieve_under_test", dest / "scripts" / "sieve.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, dest


class FakeClient:
    """Stands in for sievelib's client: records each call, and refuses `refuse`."""

    def __init__(
        self,
        refuse: str = "",
        errmsg: bytes = b"",
        server: dict[str, str] | None = None,
        active: str | None = None,
    ) -> None:
        """Refuse calls to the method named `refuse`, with `errmsg`.

        `server` holds the scripts on the server, by name, and `active` names the one
        it runs.
        """
        self.calls: list[tuple] = []
        self.refuse = refuse
        self.errmsg = errmsg
        self.server = server or {}
        self.active = active

    def _call(self, method: str, *args: str) -> bool:
        self.calls.append((method, *args))
        return method != self.refuse

    def checkscript(self, content: str) -> bool:
        """Record a CHECKSCRIPT.

        Returns:
            Whether the server accepts it.

        """
        return self._call("checkscript", content)

    def putscript(self, name: str, content: str) -> bool:
        """Record a PUTSCRIPT.

        Returns:
            Whether the server accepts it.

        """
        return self._call("putscript", name, content)

    def setactive(self, scriptname: str) -> bool:
        """Record a SETACTIVE.

        Returns:
            Whether the server accepts it.

        """
        return self._call("setactive", scriptname)

    def listscripts(self) -> tuple[str | None, list[str]] | None:
        """Record a LISTSCRIPTS.

        Returns:
            The active script and the others, as sievelib returns them.

        """
        if not self._call("listscripts"):
            return None
        return self.active, [n for n in self.server if n != self.active]

    def getscript(self, name: str) -> str | None:
        """Record a GETSCRIPT.

        Returns:
            The script, without its final newline, as sievelib returns it.

        """
        return self.server[name].rstrip("\n") if self._call("getscript", name) else None


SCRIPTS = {"helpers": "keep;", "main": 'require "include";\ninclude "helpers";'}


def test_deploy_checks_uploads_then_activates(sieve):
    """A deploy checks every script before it uploads and activates any.

    It uploads the active script last, then activates it.
    """
    module, _ = sieve
    client = FakeClient()
    module.run("deploy", client, SCRIPTS, "main")
    assert client.calls == [  # noqa: S101
        ("checkscript", "keep;"),
        ("checkscript", SCRIPTS["main"]),
        ("putscript", "helpers", "keep;"),
        ("putscript", "main", SCRIPTS["main"]),
        ("setactive", "main"),
    ]


def test_check_stores_nothing(sieve):
    """A check sends only CHECKSCRIPT."""
    module, _ = sieve
    client = FakeClient()
    module.run("check", client, SCRIPTS, "main")
    assert {call[0] for call in client.calls} == {"checkscript"}  # noqa: S101


def test_failed_check_uploads_nothing(sieve):
    """A script the server rejects stops a deploy before any upload.

    The error names the script and carries the server's message.
    """
    module, _ = sieve
    message = 'line 2: unknown command "fileintoo"'
    client = FakeClient(refuse="checkscript", errmsg=message.encode())
    with pytest.raises(module.SieveError, match="Checking helpers failed") as error:
        module.run("deploy", client, SCRIPTS, "main")
    assert message in str(error.value)  # noqa: S101
    assert client.calls == [("checkscript", "keep;")]  # noqa: S101


def test_settings_and_starter_script_load(sieve):
    """The rendered settings and starter script load, with the active script last."""
    module, dest = sieve
    settings = module.load_settings(dest / ".config" / "sieve.toml")
    scripts = module.load_scripts(settings)
    assert list(scripts)[-1] == settings.active == "main"  # noqa: S101


def test_missing_credentials_are_named(sieve, monkeypatch):
    """Each unset credential is named in the error."""
    module, _ = sieve
    monkeypatch.delenv("SIEVE_USERNAME", raising=False)
    monkeypatch.setenv("SIEVE_PASSWORD", "secret")
    with pytest.raises(module.SieveError, match="Set SIEVE_USERNAME to"):
        module.credentials()


def _import_setup(module, dest: Path, tmp_path: Path):
    """Copy the rendered settings and starter script where an import can change them.

    Returns:
        The settings, and the settings file's path.

    """
    (tmp_path / ".config").mkdir()
    config = tmp_path / ".config" / "sieve.toml"
    config.write_text(
        (dest / ".config" / "sieve.toml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.sieve").write_text("keep;\n", encoding="utf-8")
    return module.load_settings(config), config


def test_import_mirrors_the_server(sieve, tmp_path):
    """An import writes each server script, drops the starter, and sets `active`."""
    module, dest = sieve
    settings, config = _import_setup(module, dest, tmp_path)
    server = {"filters": 'require "fileinto";\nfileinto "A";\n', "lists": "keep;\n"}
    client = FakeClient(server=server, active="filters")
    assert module.import_scripts(client, settings, config) == ["filters", "lists"]  # noqa: S101
    src = tmp_path / "src"
    assert sorted(p.name for p in src.iterdir()) == ["filters.sieve", "lists.sieve"]  # noqa: S101
    assert (src / "filters.sieve").read_text(encoding="utf-8") == server["filters"]  # noqa: S101
    assert module.load_settings(config).active == "filters"  # noqa: S101
    assert "# The script the server runs." in config.read_text(encoding="utf-8")  # noqa: S101
    assert {call[0] for call in client.calls} == {"listscripts", "getscript"}  # noqa: S101


def test_import_without_an_active_script_keeps_the_setting(sieve, tmp_path):
    """With no active script on the server, an import leaves `active` as it was."""
    module, dest = sieve
    settings, config = _import_setup(module, dest, tmp_path)
    client = FakeClient(server={"lists": "keep;\n"})
    module.import_scripts(client, settings, config)
    assert module.load_settings(config).active == "main"  # noqa: S101


def test_import_rejects_names_that_cant_be_files(sieve, tmp_path):
    """A script name with a path separator stops the import before it writes."""
    module, dest = sieve
    settings, config = _import_setup(module, dest, tmp_path)
    client = FakeClient(server={"a/b": "keep;\n"}, active="a/b")
    with pytest.raises(module.SieveError, match="a/b"):
        module.import_scripts(client, settings, config)
    assert (tmp_path / "src" / "main.sieve").is_file()  # noqa: S101


def test_import_requires_committed_changes(sieve, tmp_path, monkeypatch):
    """An import refuses to run while the scripts have uncommitted changes."""
    module, _ = sieve
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "init", "-q"], cwd=tmp_path, check=True)  # noqa: S603
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.sieve").write_text("keep;\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(module.SieveError, match="Commit or discard"):
        module.require_committed([tmp_path / "src"])
    subprocess.run([*git, "add", "-A"], cwd=tmp_path, check=True)  # noqa: S603
    subprocess.run([*git, "commit", "-qm", "init"], cwd=tmp_path, check=True)  # noqa: S603
    module.require_committed([tmp_path / "src"])


def test_tasks_run_the_client(sieve):
    """Each Sieve task runs the client, which stops without an account.

    It loads the settings and scripts first (an import checks that Git has them all
    committed), then names both missing variables. The test runs the script on this
    Python, not uv, since it stops before it imports sievelib.
    """
    _, dest = sieve
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    if not (dest / ".git").exists():
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "init"]):
            subprocess.run([*git, *args], cwd=dest, check=True)  # noqa: S603
    tasks = tomllib.loads((dest / "mise.toml").read_text(encoding="utf-8"))["tasks"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("SIEVE_")}
    for name in ("sieve-check", "sieve-deploy", "sieve-import"):
        args = shlex.split(tasks[name]["run"])
        assert args[:2] == ["uv", "run"]  # noqa: S101
        result = subprocess.run(  # noqa: S603
            [sys.executable, *args[2:]],
            cwd=dest, env=env, capture_output=True, text=True, check=False,
        )  # fmt: skip
        assert result.returncode == 1, result.stderr  # noqa: S101
        assert "Set SIEVE_USERNAME and SIEVE_PASSWORD" in result.stderr  # noqa: S101
