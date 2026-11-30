# Publish mcpelevator plugins from your GitHub repository

One public repository can publish any number of independently versioned plugins. Give an administrator or registry maintainer the repository URL, such as `https://github.com/octo-lab/extensions`. They can discover everything you publish there.

## Start with a static client recipe

Choose **Use this template → Create a new repository**, select your account or organization, make the repository public and clone it. Install Python 3.10+, Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run these commands at the repository root.

```sh
python3 init.py --name studio
python3 init.py --name console
./pack --list
./pack studio
./pack console
```

The initializer derives the namespace from the GitHub origin. Supply `--repository OWNER/REPO` if your checkout has a different origin. It creates `<name>/plugin.yml`. You can move or rename that file. For example, discovery also finds `desktop/studio.yml`. It scans regular YAML files in immediate subdirectories of the repository root, accepts `.yml` and `.yaml`, and skips hidden paths, symlinks and unrelated configuration. Choose a unique plugin name within the repository. The workflow identifies each plugin by its YAML name.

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

The first six fields supply the publisher metadata. The nested `manifest` contains the contribution-specific settings. Static recipes derive their permissions from the SDK contract. For worker packages supply the host API, requests, dependencies and contributions in `manifest` and put `worker: plugin.py` at the top level. For a skill pack use `guide: GUIDE.md`. Source paths are relative to the YAML file. A TypeScript worker uses `.mts`. Keep code and documentation next to the manifest. [Cloudflare worker example](https://github.com/mcpelevator/official-plugins/tree/main/cloudflare) · [SDK contribution contracts](https://github.com/mcpelevator/mcpelevator/tree/main/backend/sdk)

## Publish a plugin

Merge the YAML and referenced files into the repository’s default branch. The manifest is the installation entry point. Each plugin can have a different version. A static client recipe needs only its YAML file. Put Python or TypeScript source in the same plugin folder and name its path in `worker`. Put a skill guide in the folder and name it in `guide`.

For a direct install, enter your repository URL in **Settings → Plugins → Install from GitHub**. Select a plugin and stage it. Inspect the version, digest, dependencies and permissions, then approve it locally. To appear in the community directory, submit the same URL. Maintainers review the version and its requested permissions. [Submission form](https://github.com/mcpelevator/plugin-registry/issues/new?template=submit-release.yml)

## Update one plugin

Change its files and increase the version in its YAML in the same pull request. Merge to the default branch. Submit the repository for review of the new version. Administrators can use **Check for updates** and compare the grants and affected Servers before approving. Already approved versions remain available in the gateway for local rollback.

Use `./pack studio` to build an optional offline package at `dist/studio/plugin.mcpe.json`. A normal online install reads the repository.
