"""Offline contract checks for the Windows-only VS Code packaging helper."""

import copy
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import package_vscode as vsix


def source_manifest():
    return json.loads((vsix.EXTENSION / "package.json").read_text(encoding="utf-8"))


def test_local_package_preserves_the_npm_source_and_uses_a_distinct_identity():
    source = source_manifest()
    before = copy.deepcopy(source)
    package = vsix.local_manifest(source)
    assert source == before
    assert source["name"] == "@microsoft/agent-os-vscode"
    assert package["publisher"] == "sanhsien-local" != source["publisher"]
    assert package["name"] == "agent-os-vscode"
    assert package["private"] is True and "scripts" not in package
    for key in ("version", "license", "author", "contributes", "dependencies", "main"):
        assert source[key] == package[key]
    with pytest.raises(ValueError, match="identity"):
        vsix.local_manifest({**source, "name": "another-extension"})


def test_walkthrough_media_points_to_files():
    for tour in source_manifest()["contributes"]["walkthroughs"]:
        for step in tour["steps"]:
            relative = step["media"]["markdown"]
            assert relative.endswith(".md"), step["id"]
            path = vsix.EXTENSION / relative
            assert path.resolve().is_relative_to(vsix.EXTENSION.resolve())
            assert path.read_text(encoding="utf-8").strip()


def test_verify_rejects_missing_files_and_wrong_identity(tmp_path):
    archive = tmp_path / "smoke.vsix"
    manifest = vsix.local_manifest(source_manifest())
    views = ["out/webviews/sidebar/main.js"]

    def fixture(*, missing=None, identity=None, extra=None):
        with ZipFile(archive, "w") as z:
            z.writestr("extension/package.json", json.dumps(identity or manifest))
            z.writestr("extension.vsixmanifest", "manifest")
            for path in vsix.runtime_files(manifest, views):
                if path != missing:
                    z.writestr(f"extension/{path}", "test fixture")
            if extra:
                z.writestr(extra, "unexpected")

    fixture()
    vsix.verify(archive, manifest, views)
    for path in (
        "out/extension.js",
        "node_modules/axios/package.json",
        "node_modules/ws/package.json",
        "assets/vendor/d3.v7.8.5.min.js",
        "walkthroughs/understand.md",
        views[0],
    ):
        fixture(missing=path)
        with pytest.raises(ValueError, match="Missing"):
            vsix.verify(archive, manifest, views)
    fixture(identity={**manifest, "publisher": "another-publisher"})
    with pytest.raises(ValueError, match="manifest mismatch"):
        vsix.verify(archive, manifest, views)
    fixture(extra="extension/out/test/runTest.js")
    with pytest.raises(ValueError, match="Development files"):
        vsix.verify(archive, manifest, views)
    fixture()
    with pytest.raises(ValueError, match="webviews"):
        vsix.verify(archive, manifest, [])


def test_output_guard_preserves_existing_artifact(tmp_path, monkeypatch):
    destination = tmp_path / "already.vsix"
    destination.write_bytes(b"existing")
    monkeypatch.setattr(sys, "argv", ["package_vscode.py", "--out", str(destination)])
    with pytest.raises(SystemExit) as result:
        vsix.main()
    assert result.value.code == 2 and destination.read_bytes() == b"existing"


def test_interrupted_build_leaves_no_output_and_can_retry(tmp_path, monkeypatch):
    destination = tmp_path / "retry.vsix"
    monkeypatch.setattr(sys, "argv", ["package_vscode.py", "--out", str(destination)])
    attempts = []

    def build(stage, result):
        attempts.append(stage)
        result.write_bytes(b"partial")
        if len(attempts) == 1:
            raise InterruptedError("compile interrupted")
        result.write_bytes(b"complete")

    monkeypatch.setattr(vsix, "build", build)
    with pytest.raises(InterruptedError, match="interrupted"):
        vsix.main()
    assert not destination.exists() and not attempts[0].exists()
    vsix.main()
    assert destination.read_bytes() == b"complete" and not attempts[1].exists()
