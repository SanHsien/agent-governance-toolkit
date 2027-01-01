"""Build a private Windows VSIX without changing the upstream npm identity."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXTENSION = ROOT / "agent-governance-typescript/agent-os-vscode"
NPM_NAME = "@microsoft/agent-os-vscode"
LOCAL_PUBLISHER = "sanhsien-local"
LOCAL_NAME = "agent-os-vscode"
INPUTS = (
    "package.json",
    "tsconfig.json",
    "tsconfig.webview.json",
    "esbuild.webview.mjs",
    "tailwind.config.js",
    ".vscodeignore",
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    "HELP.md",
    "SECURITY.md",
    "assets",
    "images",
    "snippets",
    "walkthroughs",
    "src",
)


def local_manifest(source):
    if source.get("name") != NPM_NAME:
        raise ValueError("Unexpected upstream npm identity")
    # Keep author, license, repository, activation events and contributions intact.
    manifest = {
        **source,
        "publisher": LOCAL_PUBLISHER,
        "name": LOCAL_NAME,
        "displayName": source["displayName"] + " (SanHsien local)",
        "private": True,
    }
    # Already compiled in the clean build folder. Never expose publish hooks here.
    manifest.pop("scripts", None)
    return manifest


def runtime_files(manifest, webviews):
    return {
        "HELP.md",
        "out/webviews/index.css",
        "assets/vendor/d3.v7.8.5.min.js",
        "assets/vendor/chart.v4.4.1.umd.min.js",
        manifest["icon"],
        manifest["main"].removeprefix("./"),
        *(s["path"].removeprefix("./") for s in manifest["contributes"]["snippets"]),
        *(
            step["media"]["markdown"].removeprefix("./")
            for tour in manifest["contributes"]["walkthroughs"]
            for step in tour["steps"]
        ),
        *(f"node_modules/{name}/package.json" for name in manifest["dependencies"]),
        *webviews,
    }


def verify(vsix, manifest, webviews):
    if not webviews:
        raise ValueError("No webviews to verify")
    with ZipFile(vsix) as archive:
        if bad := archive.testzip():
            raise ValueError(f"Corrupt VSIX entry: {bad}")
        names = set(archive.namelist())
        actual = json.loads(archive.read("extension/package.json"))
        for key in (
            "name",
            "publisher",
            "version",
            "main",
            "dependencies",
            "contributes",
            "private",
        ):
            if actual.get(key) != manifest[key]:
                raise ValueError(f"VSIX manifest mismatch: {key}")
        required = {
            "extension.vsixmanifest",
            *("extension/" + p for p in runtime_files(manifest, webviews)),
        }
        if missing := required - names:
            raise ValueError(f"Missing runtime files: {sorted(missing)}")
        if any(n.startswith(("extension/src/", "extension/out/test/")) for n in names):
            raise ValueError("Development files in the VSIX")


def build(stage, output):
    # The allowlist comes from Git, never from a recursive copy of a developer's workspace.
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--", *INPUTS],
        cwd=EXTENSION,
        timeout=30,
    ).decode("utf-8")
    for item in filter(None, paths.split("\0")):
        source = EXTENSION / item
        if source.is_symlink() or not source.resolve().is_relative_to(
            EXTENSION.resolve()
        ):
            raise ValueError(f"Unsafe input: {item}")
        target = stage / item
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(source, target)

    package = stage / "package.json"
    source = json.loads(package.read_text(encoding="utf-8"))
    manifest = local_manifest(source)
    npm = shutil.which("npm.cmd")
    if not npm:
        raise RuntimeError("Install Node.js 22+ and npm on Windows")
    env = {
        **os.environ,
        "npm_config_update_notifier": "false",
        "npm_config_fund": "false",
    }
    subprocess.run(
        [
            npm,
            "install",
            "--ignore-scripts",
            "--package-lock=false",
            "--prefer-offline",
            "--no-audit",
        ],
        cwd=stage,
        check=True,
        env=env,
        timeout=360,
    )
    subprocess.run(
        [npm, "run", "compile"],
        cwd=stage,
        check=True,
        env={**env, "NODE_ENV": "production"},
        timeout=180,
    )
    webviews = [
        p.relative_to(stage / "src").with_suffix(".js").as_posix()
        for p in (stage / "src/webviews").glob("*/main.tsx")
    ]
    webviews = ["out/" + p for p in webviews]
    package.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    with (stage / ".vscodeignore").open("a", encoding="utf-8") as f:
        f.write(
            "\nout/test/**\nout/**/*.map\nesbuild.webview.mjs\ntailwind.config.js\ntsconfig.webview.json\n"
        )
    subprocess.run(
        [
            "node",
            "node_modules/@vscode/vsce/vsce",
            "package",
            "--no-yarn",
            "--out",
            str(output),
        ],
        cwd=stage,
        check=True,
        env=env,
        timeout=180,
    )
    verify(output, manifest, webviews)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, required=True, help="New .vsix file outside the repository"
    )
    args = parser.parse_args()
    destination = args.out.absolute()
    if destination.suffix.lower() != ".vsix" or destination.resolve().is_relative_to(
        ROOT
    ):
        parser.error("Specify a .vsix path outside the repository")
    if destination.exists() or not destination.parent.is_dir():
        parser.error("Output already exists or its parent directory is missing")
    with tempfile.TemporaryDirectory(prefix="agt-vsix-") as temp:
        stage = Path(temp) / "extension"
        stage.mkdir()
        result = Path(temp) / "local.vsix"
        build(stage, result)
        # Move a complete package into place, with Windows' no-overwrite rename.
        with tempfile.TemporaryDirectory(
            dir=destination.parent, prefix=".agt-vsix-"
        ) as pending:
            candidate = Path(pending) / "local.vsix"
            shutil.copyfile(result, candidate)
            candidate.rename(destination)
    print(f"Verified {LOCAL_PUBLISHER}.{LOCAL_NAME}: {destination}")


if __name__ == "__main__":
    main()
