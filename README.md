# Publish mcpelevator plugins from your GitHub repository

One public repository can publish any number of independently versioned plugins. Give an administrator or registry maintainer the repository URL, such as `https://github.com/octo-lab/extensions`. They can discover everything you publish there.

## Start with a static client recipe

Choose **Use this template → Create a new repository**, select your account or organization, make the repository public and clone it. Install Python 3.10+, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run these commands at the repository root.

```sh
python3 init.py --name studio
python3 init.py --name console
uv run --locked mcpe-plugin list
./pack studio
./pack console
```

The initializer derives the namespace from the GitHub origin. Supply `--repository OWNER/REPO` if your checkout has a different origin. It creates `plugins/<name>/plugin.yml`. You can move or rename that file. For example, discovery also finds `clients/desktop/studio.yml`. It scans regular YAML files exactly two directories below the root, accepts `.yml` and `.yaml`, and skips hidden paths, symlinks and unrelated configuration. Choose a unique plugin name within the repository. The workflow identifies each plugin by its YAML name.

```yaml
namespace: io.github.octo-lab
name: studio
version: 0.1.0
summary: Adds a Studio configuration to Add to client.
license: MIT
support: https://github.com/octo-lab/extensions/issues
manifest:
  kind: client.recipe@1
  urlField: url
  credentialField: token
```

The first six fields supply the publisher metadata. The nested `manifest` contains the contribution-specific settings. Static recipes derive their permissions from the SDK contract. For worker packages supply the host API, requests, dependencies and contributions in `manifest` and put `worker: plugin.py` at the top level. For a skill pack use `guide: GUIDE.md`. Source paths are relative to the YAML file. A TypeScript worker uses `.mts` and requires the matching Node SDK at `node_modules/@mcpelevator/recipe`. Keep code and documentation next to the manifest. [Cloudflare worker example](https://github.com/mcpelevator/official-plugins/tree/main/plugins/cloudflare) · [SDK contribution contracts](https://github.com/mcpelevator/mcpelevator/tree/main/backend/sdk)

## Publish and submit

1. In your GitHub repository open **Settings → General → Releases → Enable release immutability**. Enable it before publishing the first release. [GitHub instructions](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/prevent-release-changes)
2. Commit your manifest, source, tests, lockfile and license to the default branch. `./pack studio` writes `dist/studio/plugin.mcpe.json` and prints the SHA-256.
3. Open **Actions → Publish plugin → Run workflow**, choose the default branch and enter `studio`. The workflow packs the selected plugin, runs its adjacent Python unit tests when present, creates a draft at the source commit, uploads the package, publishes the release and checks its immutability. Tags include the plugin name. Studio and Console can both publish version 0.1.0 as `studio-v0.1.0` and `console-v0.1.0`.
4. Paste **only the repository URL** in the community submission form. The registry discovers the plugin names and versions from YAML. Maintainers verify ownership and review each immutable package. You can submit a repository before its first release to see what discovery finds. A listing needs published bytes. [Submission form](https://github.com/mcpelevator/plugin-registry/issues/new?template=submit-release.yml) · [Registry guide](https://github.com/mcpelevator/plugin-registry/blob/main/CONTRIBUTING.md)
5. For direct installation, an administrator pastes the same repository in **Settings → Plugins → Install from GitHub → Find plugins**. Select the plugin and version, stage it, review the digest and permissions, then approve it locally.

## Upgrade one plugin

Change its source and increment its own three-part version in YAML. Pack, test, commit and publish that plugin again. The registry rescans previously listed publishers daily. Submit the same URL to request an immediate review. Each release keeps the exact bytes previously approved. An administrator chooses **Check for updates → Review update**, compares grants and affected Servers, then approves the staged version. The other plugins in the repository keep their own versions.

The authoring tools use a committed uv lockfile for reproducible builds. The static recipe SDK validates its own wire format. For other contributions the packer caches the matching gateway verifier on first use, then inspects the packed JSON as data before writing the asset. It obtains the revision from the installed SDK. To use an existing offline checkout of the verifier, set `MCPE_VALIDATOR_HOST` to its root. Normal releases require changes only to your plugin. To upgrade the authoring SDK, update its source revision in `pyproject.toml`, run `uv lock`, pack and test your plugins, and review the lockfile change. Gateway compatibility comes from the package's host API and contribution contract. The registry independently verifies the uploaded asset and computes its digest. Registry review and gateway approval are separate decisions.
