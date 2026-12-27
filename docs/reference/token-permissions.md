# Secrets and Tokens

This page lists the credentials this project needs and why. No workflow needs a
Personal Access Token: CI runs as GitHub's built-in `GITHUB_TOKEN`, and repo setup uses your own CLI session.

## CLI Session

=== "GitHub"

    Repo setup (and, in Template projects, the integration test scripts) runs as whoever is
    logged in via `gh auth login`. That session needs the `repo` and `workflow` scopes, which
    `gh auth login` grants by default. Check with `gh auth status`.

## Secrets

CI reads each secret below. Store them as [Secret Management](../secret-management/index.md)
describes.

### APPRISE_URL

With `template_update_alerts`, the Copier update check needs a secret named
**APPRISE_URL**.
It's an [Apprise](https://github.com/caronc/apprise) URL for wherever the notifications should go:
email, Slack, Discord, ntfy, Pushover, or one of 80+ other services. Apprise's docs give each
service's URL format.

### CODECOV_TOKEN

(GitHub with `code_coverage` only.) The PR validation workflow uploads `coverage.xml` to
[Codecov](https://codecov.io/) with this token. Copy it from the repo's settings page on
codecov.io after installing the Codecov GitHub App (see [Prerequisites](../getting-started/prerequisites.md)).

### SIEVE_USERNAME and SIEVE_PASSWORD

(Standard projects only.) PR Validation and Sieve (Auto): Deploy sign in to the
mail account's ManageSieve server with these, as `mise run sieve-check` and
`mise run sieve-deploy` do locally.

With Thundermail, **SIEVE_USERNAME** is the account's email address, and **SIEVE_PASSWORD** is
an app password: create one in the Thundermail dashboard, so CI never holds the account's own
password, and you can revoke it alone. With a manual server, use the sign-in your provider
gives for ManageSieve, preferring an app-specific password where it offers one. CI signs in
with SASL PLAIN, over TLS.
