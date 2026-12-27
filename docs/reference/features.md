# Features

## Core

### Support for Public (Open-Source) and Private (Closed-Source) Repositories

Both public (open-source) and private (closed-source) repos are supported. See [`project_visibility`](template-questions.md#project_visibility-public-private) for what differs.

### Support for Existing Projects

The template can create a new project or apply to an existing repo. See [Applying to an Existing Project](../getting-started/existing-project.md).

### Support for Template Updates

[Copier](https://github.com/copier-org/copier) keeps projects in sync with their parent template. A scheduled GitHub Actions workflow checks for new template releases, and `mise run copier-update` applies them. See [Updating from the Parent Template](../maintaining/updating-from-template.md).

### Support for Child/Recursive Templates

Build your own template from this one; it can keep receiving this template's updates. See [Template Projects](#template-projects) and [Extending This Template](../maintaining/extending-the-template.md).

### Project Lifecycle

A project's [`lifecycle`](template-questions.md#lifecycle-pre-alpha-alpha-beta-stable-inactive) (Pre-Alpha, Alpha, Beta, Stable, or Inactive) drives a managed notice at the top of the README. Lifecycle only moves forward (Pre-Alpha to Alpha to Beta to Stable); Inactive is reachable from any state. Change it with `mise run set-lifecycle`.

### AI Agent Instructions

Optionally (via [`agent_instructions`](template-questions.md#agent_instructions-yes-no)), an `AGENTS.md` describes the project's conventions for AI coding agents.

### Code Coverage Reporting

Optionally (via [`code_coverage`](template-questions.md#code_coverage-yes-no)), PR validation publishes a Cobertura `coverage.xml` from the repo root to [Codecov](https://about.codecov.io/). Your own test command produces the file.

### Azure Key Vault Secrets

Optionally (via [`secrets_store`](template-questions.md#secrets_store-platform-secrets-azure-key-vault)), CI reads its secrets from an Azure Key Vault at run time instead of from platform secrets, signing in through a federated identity, so no Azure credential is stored in GitHub. See [Azure Key Vault](../secret-management/azure-key-vault.md).

## Sieve

A Standard project made from this template manages a mail account's Sieve filters:

- Thundermail, or any ManageSieve server, chosen by the
  [`email_provider`](template-questions.md#email_provider-thundermail-manual) answer
- `mise run sieve-import` copies the account's existing filters into the project; `mise run sieve-check` checks the scripts against the server; `mise run sieve-deploy` deploys them
- Every PR lints the scripts with [check-sieve](https://github.com/dburkart/check-sieve) and checks them against the server
- Each push to `main` that changes them deploys them

## Repository Management

- Creation of new repos and branches
- Repo settings and branch protection (on GitHub, applied from `.github/settings.yml` by [gh-settings](https://github.com/noirbizarre/gh-settings)); see [Manual Repo Settings](manual-repo-settings.md)
- Creation of useful non-default issue labels: `awaiting pr` and `blocked`
- On public GitHub repos, [CodeQL](https://codeql.github.com/) code scanning and private vulnerability reporting are enabled
- Contributor management and crediting via [All Contributors](https://allcontributors.org/)
- Dependency updates via the [Renovate](https://www.mend.io/renovate/) [GitHub Marketplace App](https://github.com/marketplace/renovate/)
- `mise run renovate-lookup`, a local Renovate dry run that shows which dependencies it detects before you push
- Locked tool installs: `mise.lock` records each mise tool's download and checksum, CI installs with `--locked`, and each Renovate PR is relocked before it's validated
- A monthly repo health check that link-checks the whole repo and checks each pinned tool version against [OSV.dev](https://osv.dev/) with `mise audit`
- On GitHub, each scheduled workflow re-enables itself on each scheduled run, so GitHub doesn't disable it after 60 days without repo activity
- Notifications via [Apprise](https://github.com/caronc/apprise) (Slack, Teams, email, and many more) when a template update is available (with `template_update_alerts`); `mise run provision-secrets` sets the secrets these need (see [Secrets and Tokens](token-permissions.md))

## Documentation

Documentation is set up with [Zensical](https://zensical.org/), the successor to the end-of-life [mkdocs-material](https://squidfunk.github.io/mkdocs-material/).

- Multiple choices of documentation target:
    - GitHub Pages: built and versioned for each release, keeping earlier versions
    - A `docs-site` folder in the repo: rendered HTML for offline use, rebuilt from the latest `main`
    - None (Standard projects only): no site; `docs/` stays as Markdown in the repo
- Local preview via `mise run docs-server`
- Fonts served from the docs site itself, so readers' browsers never contact Google
- Starter pages for prerequisites, branching, releasing, updating from the parent template, secrets, and manual repo settings

## Code Management and Formatting

- Repo-local dev tool installation via [mise](https://github.com/jdx/mise), with tool caches kept under `.cache/`; see [Development](../maintaining/development.md)
- Linting and formatting on every commit via [prek](https://prek.j178.dev/):
    - Commit message linting via [committed](https://github.com/crate-ci/committed)
    - GitHub Actions linting and security checks via [jactionlint](https://github.com/jdx/jactionlint)
    - `.github/settings.yml` validation via [gh-settings](https://github.com/noirbizarre/gh-settings) (GitHub only); PR Validation also reminds you to apply a changed file after merging
    - Link checking via [lychee](https://github.com/lycheeverse/lychee)
    - Markdown linting via [rumdl](https://github.com/rvben/rumdl)
    - Python linting and formatting via [Ruff](https://github.com/astral-sh/ruff) (Template projects only)
    - Secret scanning via [betterleaks](https://github.com/betterleaks/betterleaks), which also runs in PR Validation; see [Secret Management](../secret-management/index.md#keeping-secrets-out-of-the-repo)
    - Shell script linting via [ShellCheck](https://github.com/koalaman/shellcheck)
    - Spell checking via [typos](https://github.com/crate-ci/typos)
    - TOML linting and formatting via [Tombi](https://github.com/tombi-toml/tombi)
    - YAML linting via [ryl](https://github.com/owenlamont/ryl)
    - General hygiene: merge conflict markers, trailing whitespace, final newlines, byte order marks, LF line endings, and filename case conflicts

## CI/CD

- PR validation: the PR title must be a [Conventional Commit](https://www.conventionalcommits.org/), and prek runs against every file the PR changes, or every file when a tool pin or tool config changes (link checks run on every file only when lychee's own pin or config changes)
- Version number calculation, changelog updating, releasing, and tagging via
  [Knope](https://knope.tech/): each push to `main` updates a release PR, and merging it publishes the release; see [Releasing](../maintaining/releasing.md)
- A manually triggered prerelease (alpha, beta, or rc) workflow
- Maintenance lines (`release/<major>.x` branches) that release fixes for an older major with their own release PR; see [Branching](../maintaining/branching.md#maintenance-lines)
- On GitHub, third-party actions are pinned to commit SHAs, and Renovate keeps those pins current

## Support Files

- `.gitignore`, set to ignore macOS `.DS_Store` files, Windows `Thumbs.db` files, and tool caches (plus Python bytecode caches in Template projects)
- `CHANGELOG.md`, maintained by Knope
- `AGENTS.md`, instructions for AI coding agents
- `CODE_OF_CONDUCT.md`, derived from [The Contributor Covenant](https://www.contributor-covenant.org/) (public projects only)
- `CONTRIBUTING.md`, a guide for first-time contributors (public projects only)
- Issue forms for bug reports, feature requests, and questions, plus a chooser link for private vulnerability reports (public projects only)
- A pull request template reminding contributors that PR titles must be Conventional Commits (public projects only)
- `LICENSE`, a copy of the [MIT License](https://choosealicense.com/licenses/mit/) (public projects only)
- `README.md`, laid out for a product (Standard projects) or a template (Template projects)
- `SECURITY.md`, pointing vulnerability reports to GitHub's private reporting (public projects only)

## Template Projects

Choosing `project_type: Template` adds tooling for building and maintaining a template of your own (see [Development](../maintaining/development.md#tasks) for the full task list):

- An unrendered copy of the parent template's `template/` directory, so your template starts from (and can keep receiving) everything above. A leaf template (`extensible_template: No`) gets it without the template-only files or the project-type conditions in the rest, since its projects are never templates
- A pytest render-validation suite that renders every answer combination in an answer matrix and checks the output (`mise run test`)
- [Integration tests](../maintaining/integration-testing/index.md) that create real throwaway repos on GitHub (`mise run integration-test-gh`)
- `mise run template-docs-server`, a live preview of your template's docs rendered under every answer combination
- Python linting and formatting via Ruff for the template's own scripts and tests
- On every `copier update`, any parent template change worth releasing is turned into a Knope changeset, so it reaches your own changelog and version bump instead of disappearing into a single update commit

## Editor Configuration

[Visual Studio Code](https://code.visualstudio.com/) settings and extension recommendations are included.
