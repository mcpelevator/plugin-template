# Publish a mcpelevator plugin

This GitHub template starts a static **Add to client** recipe in your own public repository. You own its source, tests, issues, license and releases. Once you publish an immutable release, a gateway administrator can install it directly. Community discovery adds a review for each version.

## Using a shared publisher repository

A team can keep several plugins in an existing repository, each with its own source directory and qualified ID. The starter workflow packs the root recipe. In a shared repository, configure the publisher workflow to pack the chosen plugin directory and attach its output as `plugin.mcpe.json`. Use a distinct `vX.Y.Z` tag for each release across the repository. The registry can delegate several package names to the same numeric repository ID. [Shared-repository example and v1 version limits](https://github.com/pacnpal/mcpelevator-plugins/blob/main/CONTRIBUTING.md#can-several-plugins-live-in-one-repository)

## Create and pack the first version

1. Choose **Use this template → Create a new repository**. Select your GitHub account or organization, make the repository public and clone it.
2. Install Git, Python 3.10 or later and [uv](https://docs.astral.sh/uv/getting-started/installation/). Create and pack your recipe from the new clone.

   ```sh
   python3 init.py
   ./pack
   ```

   `init.py` creates `recipe.json` using the owner of your GitHub remote as the namespace and the repository name as the package name, dropping the `mcpelevator-plugin-` prefix. Use `python3 init.py --name studio` to choose the package name at creation. For a clone without a GitHub origin, supply `--repository OWNER/REPO`.
3. Edit `recipe.json`. The `version` in this file is the plugin version. The starter requests the selected endpoint URL and a literal token placeholder. Set `urlField` and `credentialField` to the configuration keys your client uses. Run `./pack` again. It validates the source, writes `plugin.mcpe.json`, checks the packed recipe and prints its SHA-256.
4. Commit and push your source and license. The release workflow packs the asset from that commit. Keep the generated `plugin.mcpe.json` out of source control as configured in this starter.

## Publish and submit

1. In your publisher repository open **Settings → General → Releases** and enable **Enable release immutability** before publishing. [GitHub instructions](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes)
2. Open **Actions → Publish plugin → Run workflow**. Select the default branch. The workflow drafts a release at that commit, attaches the packed file, publishes it, and checks immutability. For version `0.1.0`, copy the release URL ending in `/releases/tag/v0.1.0`. If doing this manually, attach the file to the draft before publishing.
3. For a direct install, paste that URL into **Settings → Plugins → Install from GitHub**, choose the exact version and stage it. The administrator sees **Direct from publisher** and must approve the digest and grants. The starter appears in **Add to client** after approval.
4. For a reviewed listing, open the registry's submission form and paste the same URL. Supply the plugin ID, purpose, license, support link, runtime and grants. A maintainer verifies the asset and namespace and opens or reviews the listing PR. You can also generate that PR yourself. [Submit a release](https://github.com/pacnpal/mcpelevator-plugins/issues/new?template=submit-release.yml) · [Complete submission guide](https://github.com/pacnpal/mcpelevator-plugins/blob/main/CONTRIBUTING.md)

## Release an update

Keep the same plugin ID. Edit the source and increase the three-part version in `recipe.json`. Repack, test, commit, and run **Publish plugin** again. Submit the new immutable release URL for community review and explain changes in grants, dependencies or behavior. Administrators use **Check for updates → Review update → Approve update**. The previously approved version stays selected during review. [Published pilot](https://github.com/pacnpal/mcpelevator-plugin-client-recipe/releases/tag/v0.1.0)

## Where the SDK comes from

`./pack` uses `uv run --locked` with the project's `uv.lock`. The lock resolves the Python authoring CLI from the gateway repository's `backend/sdk` directory. Local validation, CI and publishing all use the same SDK revision. A normal plugin release only needs your edits to `recipe.json` and any other plugin source. You do not have to look up a gateway commit.

`pyproject.toml` describes the authoring tools. The virtual project's version belongs to the tool environment. The plugin declares its own version in `recipe.json` and its packed manifest declares the host API requirement. A gateway install uses the manifest, package bytes and local approval. A reviewer can reproduce an older plugin build from the publisher's source commit and committed lockfile.

To intentionally upgrade the SDK, run the following in a separate tooling change, inspect the lockfile diff, and test your recipe before committing it.

```sh
uv lock --upgrade-package mcpelevator-recipe
./pack
git diff -- uv.lock
```

For an existing publisher project, the same release contract works with a compatible SDK wheel or npm tarball and your own build tools. Use the contribution-specific SDK pack command and tests when publishing another kind of plugin. Keep the matching release tag and `plugin.mcpe.json` asset name. [SDK commands and examples](https://github.com/pacnpal/mcpelevator/tree/main/backend/sdk)
