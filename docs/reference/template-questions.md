# Template Questions

This page covers what each Copier question controls and what it sets up. The questions not
listed (`repo_name`, `author_name`, `project_name`, `project_description`) only set their own
value. Repo setup authenticates through your `gh auth login` session, not a
token; see [Prerequisites](../getting-started/prerequisites.md) and
[Secrets and Tokens](token-permissions.md).

Questions marked as fixed after the first copy aren't asked again on update; Copier keeps the
recorded answer.

## `repo_setup_actions`: Create Repo / Set Repo Rules / None

Controls which setup runs after the copy. Choosing anything but `None` runs a check that the
GitHub CLI (`gh`) is installed and logged in before Copier continues; see
[Prerequisites](../getting-started/prerequisites.md). Fixed after the first copy.

- **Create Repo** creates the remote repo. It also sets Actions workflow permissions, sets up
  GitHub Pages when used, turns on Dependabot alerts, and, for public repos, enables CodeQL
  default setup and private vulnerability reporting.
- **Set Repo Rules** applies the same settings to an existing repo without creating one.
- **None** skips all of it; create the repo and apply its settings yourself.

GitHub projects get `.github/settings.yml` whatever you choose. Create Repo and Set Repo Rules
apply it with [gh-settings](https://github.com/noirbizarre/gh-settings); with None, run `mise run
sync-repo-settings` once the repo exists, or apply it by hand with
[Manual Repo Settings](manual-repo-settings.md).

## Repo location: `github_username` / `github_org`

Where the repo lives. Fixed after the
first copy.

- **`github_username`**: your GitHub username. It defaults to the username in a GitHub noreply
  `user.email` (`12345+username@users.noreply.github.com`); with any other email, check the
  default before accepting it.
- **`github_org`**: the organization that owns the repo. Leave it as `None` to create the repo
  under `github_username`.

## `project_type`: Standard / Template

The other foundational decision; see
[the home page](../index.md#the-big-decision). Fixed after the first copy.

**Standard** generates a project repo, a starting point for whatever the project is for.
**Template** also generates:

- its own `copier.yml`, so the project can be used as a Copier template, as this repo is;
- fuller docs about the template's own features, including this page;
- template-authoring tasks such as `mise run integration-test-gh`.

See [Extending This Template](../maintaining/extending-the-template.md) for what comes next:
whether your template will be extended in turn, and checklists for adding to it.

## `extensible_template`: Yes / No

Asked only for `Template`: whether other Copier templates will be built from this one.

- **No** (the default for a new copy) makes a leaf template. Its projects are always
  Standard, so its copy of `template/` leaves out the template-only files (the child
  `copier.yml`, tests, scripts, and template docs) and has the `is_template`,
  `is_standard`, and `is_extensible` conditions folded out of the files it keeps. Its own
  `copier.yml` doesn't ask `project_type`. Most templates, such as a company's internal deployment template, are
  leaf templates.
- **Yes** makes an extensible template. It keeps the whole `template/`, so its projects
  can be templates too, as this template's are.

An existing Template project is asked once on its next update, with yes preselected, which
keeps its current behavior. Answering no then removes the template-only files from its
`template/`. See [Extending This Template](../maintaining/extending-the-template.md#start-here-will-other-templates-build-on-yours).

## `releases`: Yes / No

Asked only for `Standard`: whether the project publishes versioned releases. A Template project
always does.

- **Yes** sets up the release tooling: [Knope](https://knope.tech/), `CHANGELOG.md`, the
  release workflows, and the [`lifecycle`](#lifecycle-pre-alpha-alpha-beta-stable-inactive)
  question.
- **No** (the default) leaves all of that out, for a repo that deploys or configures something
  instead of shipping it, as a Sieve project deploys its scripts to a mail server. An existing
  project that answers no loses its release tooling on that update.

A template whose projects never release, such as one for deployment repos, can stop asking:
in its `copier.yml`, set the question's `default: false` and `when: false`.

## `project_visibility`: Public / Private

A Public repo is an open-source project: visible to anyone and open to contributions. A Private
repo is closed-source and requires authentication to access. Fixed after the first copy.
Private repos omit what only public code needs:

- **All Contributors**: `.all-contributorsrc` and its workflow, which credit contributors in the
  README. The first copy credits you (`github_username`) for every contribution type the
  workflow detects from your own pull requests, so it never opens one to credit you.
- **`CODE_OF_CONDUCT.md`** and **`CONTRIBUTING.md`**. Add your own if you want them; template
  updates leave files the template doesn't generate alone.
- **`LICENSE`**: see `license` below.
- **GitHub security scanning**: CodeQL default setup, private vulnerability reporting, and
  secret scanning with push protection. These are free on public repos and need a paid GitHub
  Advanced Security license on private ones; see [Manual Repo Settings](manual-repo-settings.md)
  to enable secret scanning by hand. The betterleaks prek hook scans for secrets either way; see
  [Keeping Secrets Out of the Repo](../secret-management/index.md#keeping-secrets-out-of-the-repo).

## `license`: MIT / None

Controls whether a `LICENSE` file is generated and whether the README states MIT licensing. It
defaults to `MIT` for public repos and `None` for private ones, which can't choose `MIT`: a
license only matters once others can see the code. With `None` on a public repo, the setup
checklist reminds you to add a license; without one, nobody may legally use, copy, or
contribute to the code.

## `zensical_target`: GitHub Pages / docs-site Directory in Repo / None

Chooses where the built docs go, if anywhere. Fixed after the first copy.

- **GitHub Pages**: `.github/workflows/docs-auto-zensical.yml` deploys them. A project that
  publishes releases uses `mike` to keep versions (`latest`, `dev`, and one per release); one
  that doesn't deploys a single site, rebuilt from the latest `main`.
- **docs-site Directory in Repo**: `.github/workflows/docs-auto-zensicalcommit.yml` builds them
  into a committed `docs-site/` folder, rebuilt from the latest `main`, with no version history.
- **None**: no site, no Zensical, and no docs workflow; `docs/` stays as Markdown,
  read in the repo. Standard projects only.

## `lifecycle`: Pre-Alpha / Alpha / Beta / Stable / Inactive

Asked only when [`releases`](#releases-yes-no) is yes. Controls the status notice at the top of
the README. Change it with `mise run set-lifecycle`,
which updates or removes the notice:

- **Pre-Alpha** / **Alpha**: not ready for public use.
- **Beta**: use with caution.
- **Stable**: production-ready; no notice.
- **Inactive**: no longer under active development.

Moving to Stable for the first time pins the next release to `1.0.0` in
`.config/knope-release-override.json`; see [Releasing](../maintaining/releasing.md#graduating-to-100).

## `agent_instructions`: Yes / No

Whether to generate `AGENTS.md`, the repo's conventions for AI coding agents.

## `code_coverage`: Yes / No

Whether to publish code coverage: through the Codecov GitHub Action. It publishes a Cobertura `coverage.xml`
from the repo root but doesn't generate one. Your test command, or a language-specific child
template, produces it: for example `pytest-cov`'s `--cov-report=xml` for Python, or Pester's
`-CodeCoverage` for PowerShell.

## `template_update_alerts`: Yes / No

Whether Monthly Maintenance's Copier Update Check job notifies `APPRISE_URL` when the parent
template publishes a new release. Choose no for a project that doesn't keep up with the
template: the job is left out, and on GitHub, so is the `APPRISE_URL` secret, which nothing
else there reads. `mise run copier-update` still updates the project whenever you run it.

## `secrets_store`: Platform Secrets / Azure Key Vault

Where CI reads its secrets (`APPRISE_URL` with `template_update_alerts`, `CODECOV_TOKEN` with
`code_coverage`, and, in a Standard project, `SIEVE_USERNAME` and `SIEVE_PASSWORD`); see
[Secrets and Tokens](token-permissions.md). A Template project with neither of the first two
reads no secrets, so Copier doesn't ask, and uses Platform Secrets.

- **Platform Secrets** (the default) keeps them as GitHub Actions secrets.
- **Azure Key Vault** reads them from a vault at run time, signing in through a federated
  identity. Copier writes a settings file for you to fill in: the
  `.github/actions/key-vault-settings` action's outputs hold the vault's name and the Entra
  app's client and tenant IDs. It also holds each secret's name in
  the vault (by default its CI name with hyphens for underscores, such as `APPRISE-URL`, since
  Key Vault names allow no underscores). The vault's owner adds the secrets;
  `mise run provision-secrets` doesn't. See
  [Azure Key Vault](../secret-management/azure-key-vault.md) for the setup.

## `renovate_parent_dependencies`: Yes / No

Whether Renovate opens PRs for the dependencies a project inherits from its parent template:
the tools pinned in `mise.toml`, the actions in its workflows, and, in a
Template project, the pins under `template/`.

- **No** (the default for a new copy) leaves them to template updates, which bring the same
  bumps. Renovate's PRs for them would edit lines the parent also changes, so each one becomes
  a conflict in the next update. Renovate still updates the project's own dependencies,
  including any that share a name with a parent's but live in its own manifests.
- **Yes** (the default for a project that existed before this question) keeps every pin
  current between updates, at the cost of those conflicts.

## `email_provider`: Thundermail / Manual

Which provider hosts the mailbox the project's Sieve scripts filter. It sets the ManageSieve
server in `.config/sieve.toml`, which the project checks its scripts against and deploys them
to. Asked only for Standard projects: a Template project deploys no scripts of its own.

- **Thundermail** (the default) uses `mail.thundermail.com` on port 4190 with implicit TLS.
  Sign in with an app password from the Thundermail dashboard, not your account password.
- **Manual** asks for the server in the three questions below.

## Manual server: `sieve_host` / `sieve_port` / `sieve_tls`

Asked only when `email_provider` is `Manual`.

- **`sieve_host`**: the server's bare host name, such as `mail.example.com`.
- **`sieve_port`**: its port; 4190, the standard ManageSieve port, by default.
- **`sieve_tls`**: `STARTTLS` (the default, as RFC 5804 specifies) upgrades a plain connection;
  `Implicit TLS` encrypts it from the start. Check your provider's documentation for which one
  its server accepts.

To change the server later, edit `.config/sieve.toml`, or update with new answers, such as
`mise run copier-update -- --data sieve_host=mail.example.org`.
