"""Create an SDK recipe using this publisher's GitHub repository identity."""
import argparse
import json
from pathlib import Path
import re
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("--repository", help="public GitHub OWNER/REPO (default: origin)")
parser.add_argument("--name", help="qualified ID's package name")
args = parser.parse_args()
remote = args.repository or subprocess.check_output(["git", "remote", "get-url", "origin"], text=True).strip()
match = re.fullmatch(r"(?:(?:https://github\.com/|git@github\.com:))?([\w-]+)/([\w.-]+)", remote.removesuffix(".git"))
if not match:
    parser.error("Supply --repository OWNER/REPO")
owner, repo = match.groups()
name = args.name or repo.lower().removeprefix("mcpelevator-plugin-")
if not re.fullmatch("[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
    parser.error("Supply --name with a lowercase package name")
namespace = "io.github." + owner.lower()
directory = Path("plugins") / name
directory.mkdir(parents=True, exist_ok=True)
with (directory / "plugin.yml").open("x", encoding="utf-8") as output:
    output.write(f"""namespace: {namespace}
name: {json.dumps(name)}
version: 0.1.0
summary: Adds a {name} configuration to Add to client.
license: MIT
support: https://github.com/{owner}/{repo}/issues
manifest:
  kind: client.recipe@1
  urlField: url
  credentialField: token
""")
print(f"Created {directory}/plugin.yml")
