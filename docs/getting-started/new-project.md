# Creating a New Project

1. Complete the [Prerequisites](prerequisites.md), which include installing mise.
1. Clone this repository and open it in your terminal.
1. Install the tools the template needs:

    ```bash
    mise trust
    mise install
    ```

1. Create the project, replacing the path at the end with where it should go:

    ```bash
    mise x "--" copier copy --trust https://github.com/postmodern-templates/sieve-template $HOME/local-repo-path-here
    ```

See [Template Questions](../reference/template-questions.md) for what each prompt controls.

## After Creation

What's left to do depends on your `repo_setup_actions` answer.

=== "Create Repo"

    === "GitHub"

        The copy step has already:

        - Created the remote repo, pushed an initial commit to `main`, and opened the first
          release PR (proposing `0.1.0`, or `1.0.0` if `lifecycle` is `Stable`)
        - Applied `.github/settings.yml` with gh-settings: the repo settings, labels, branch
          protection ruleset, permission for workflows to open pull requests, and GitHub
          Pages, if `zensical_target` is `GitHub Pages`
        - Turned on Dependabot alerts, which Renovate reads to open vulnerability fix PRs
        - Enabled CodeQL code scanning and private vulnerability reporting, if the repo is public
        - Opened a **Template Setup Checklist** issue

        Then finish setup:

        1. Run `mise run provision-secrets` to set the secrets CI needs; see [Secrets and
           Tokens](../reference/token-permissions.md).
        1. Work through the setup checklist issue.
        1. Merge the first release PR once PR Validation passes; see [Releasing](../maintaining/releasing.md).
