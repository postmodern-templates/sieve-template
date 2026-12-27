# Platform Secrets

With `secrets_store: Platform Secrets`, CI reads its secrets from GitHub Actions secrets.
[Secrets and Tokens](../reference/token-permissions.md#secrets) says how to get each value.

## Set Them with mise

Once you have each value, run `mise run provision-secrets`. It prompts for each one through
`gh secret set`, masked as you type and
never passed as a command-line argument. Rerun it any time, for example to rotate a value.

## Set Them by Hand

=== "GitHub"

    Add each secret to the repo:

    === "Web"

        Under the repo's **Settings > Secrets and variables > Actions**, choose **New
        repository secret**, enter the name and value, and choose **Add secret**.

    === "CLI"

        In the repo, run this once per secret; it prompts for the value:

        ```sh
        gh secret set APPRISE_URL
        ```
