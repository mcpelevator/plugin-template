"""Build one SDK package from plugins/<name>/plugin.yaml."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

import yaml

NAME = re.compile(r"[a-z][a-z0-9-]{0,79}")
NAMESPACE = re.compile(r"[a-z][a-z0-9]*(?:[.-][a-z0-9]+)*")
VERSION = re.compile(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}")
FIELDS = {"name", "namespace", "version", "summary", "license", "support", "manifest", "worker", "guide"}


class ManifestLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.events.AliasEvent):
            raise ValueError("YAML aliases are not supported")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode) or key.tag != "tag:yaml.org,2002:str":
                raise ValueError("Use string keys in plugin.yaml")
            if key.value in seen:
                raise ValueError(f"Duplicate YAML field: {key.value}")
            seen.add(key.value)
        return super().construct_mapping(node, deep)


def descriptor(path):
    with path.open("rb") as f:
        data = f.read(131073)
    if len(data) > 131072:
        raise ValueError("plugin.yaml exceeds 128 KiB")
    doc = yaml.load(data, Loader=ManifestLoader)
    if not isinstance(doc, dict) or doc.keys() - FIELDS:
        raise ValueError("Expected a plugin descriptor with supported fields")
    for key in ("name", "namespace", "version", "summary", "license", "support"):
        if not isinstance(doc.get(key), str) or not doc[key].strip():
            raise ValueError(f"{key} must be a nonempty string")
    if not NAME.fullmatch(doc["name"]) or not NAMESPACE.fullmatch(doc["namespace"]) or len(doc["namespace"]) > 80:
        raise ValueError("Invalid plugin name or namespace")
    if not VERSION.fullmatch(doc["version"]) or len(doc["version"]) > 40:
        raise ValueError("Use a three-part version string")
    if len(doc["summary"]) > 512 or len(doc["license"]) > 200 or len(doc["support"]) > 2048 or not re.fullmatch(r"https://[^\s]+", doc["support"]):
        raise ValueError("Check the listing summary, license and HTTPS support URL")
    if path.parent.name != doc["name"]:
        raise ValueError("The plugin directory must match its name")
    manifest = doc.get("manifest")
    if not isinstance(manifest, dict) or {"namespace", "id", "name", "version", "worker"} & manifest.keys():
        raise ValueError("Define identity, version and worker once at the top of plugin.yaml")
    if "worker" in doc and "guide" in doc:
        raise ValueError("Choose a worker or a skill guide")
    return doc


def package(path, doc):
    manifest = dict(doc["manifest"])
    manifest.update(name=doc["name"], version=doc["version"])
    recipe = manifest.get("kind") == "client.recipe@1"
    manifest["namespace" if recipe else "id"] = doc["namespace"]
    args = []
    for key, command in (("worker", "pack-blueprint"), ("guide", "pack-skills")):
        if key in doc:
            if recipe or not isinstance(doc[key], str):
                raise ValueError(f"Unexpected {key} for this manifest")
            base = path.parent.resolve()
            source = (base / doc[key]).resolve()
            if not source.is_relative_to(base) or not source.is_file():
                raise ValueError(f"{key} must be a file in the plugin directory")
            args = [command, str(source)]
    if not args and not recipe:
        # Static SDK wire manifests already contain their complete contribution data.
        return (json.dumps(manifest, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
    with tempfile.TemporaryDirectory() as temp:
        src = Path(temp) / "manifest.json"
        src.write_text(json.dumps(manifest, allow_nan=False), encoding="utf-8")
        command = [args[0], str(src), args[1]] if args else ["pack", str(src)]
        return subprocess.check_output(["mcpe-recipe", *command])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["list", "pack", "tag", "info"])
    cli.add_argument("name", nargs="?")
    args = cli.parse_args()
    try:
        paths = sorted(Path("plugins").glob("*/plugin.yaml"))
        if args.action == "list":
            for path in paths:
                d = descriptor(path)
                print(f"{d['name']}\t{d['version']}\t{d['summary']}")
            return
        if args.name is None and len(paths) == 1:
            path = paths[0]
        elif args.name and NAME.fullmatch(args.name):
            path = Path("plugins") / args.name / "plugin.yaml"
        else:
            cli.error("Choose a plugin by name. Use 'list' to see available plugins.")
        d = descriptor(path)
        tag = f"{d['name']}-v{d['version']}"
        if args.action == "tag":
            print(tag)
        elif args.action == "info":
            print(json.dumps({k: d[k] for k in ("namespace", "name", "version", "summary", "license", "support")}))
        else:
            data = package(path, d)
            output = Path("dist") / d["name"] / "plugin.mcpe.json"
            output.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as f:
                f.write(data)
            Path(f.name).replace(output)
            print(f"{tag}  {hashlib.sha256(data).hexdigest()}  {output}")
    except (ValueError, TypeError, KeyError, OSError, RecursionError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        cli.exit(1, f"{exc}\n")
