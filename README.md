# Publish a mcpelevator plugin

1. Select **Use this template → Create a new repository**. Choose your account or organization and make the repository public. Clone your new repository.
2. Run `python3 init.py` in the clone. It creates `recipe.json` with your GitHub namespace and version 0.1.0. Use `--name client-recipe` to choose a different package name. Set the URL and credential-placeholder field names for your client.
3. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run `./pack`. This validates the recipe with a pinned gateway SDK, writes `plugin.mcpe.json`, tests the result and prints its SHA-256. Commit the recipe. Keep your license, tests and issues here.
4. Under **Settings → General → Releases**, enable **Enable release immutability**. Open **Actions → Publish plugin → Run workflow** and select the default branch. It drafts the matching tag at the checked-out commit, uploads the SDK bytes, then publishes. A manual alternative is to draft the release in GitHub, upload the file printed by `./pack` and publish it. Increase the version for every update.
5. Paste the release URL into **Settings → Plugins → Install from GitHub** on your gateway. For community review, submit that version to the [registry](https://github.com/pacnpal/mcpelevator-plugins/blob/main/CONTRIBUTING.md). Each version still needs digest-and-grants approval.

The starter declares a static client recipe. For other supported contribution points use the corresponding [SDK pack command and tests](https://github.com/pacnpal/mcpelevator/tree/main/backend/sdk) in `pack`. Keep the same release filename and tag convention. See a [published example](https://github.com/pacnpal/mcpelevator-plugin-client-recipe/releases/tag/v0.1.0).
