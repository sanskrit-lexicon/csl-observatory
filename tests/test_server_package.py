"""Installing must keep foreign files, and undo must restore the site exactly."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "server_package.py"
spec = importlib.util.spec_from_file_location("server_package", SCRIPT)
server_package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server_package)


def write(folder: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")


def tree(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): p.read_text(encoding="utf-8") for p in sorted(folder.rglob("*")) if p.is_file()}


def make_package(work: Path, version: str, files: dict[str, str]) -> Path:
    """The same files for two dictionaries, aaa and bbb."""
    package = work / version
    package.mkdir()
    for code in ("aaa", "bbb"):
        write(work / f"src-{version}" / code, files)
        with tarfile.open(package / f"{code}.tar.gz", "w:gz") as tar:
            for name in files:
                tar.add(work / f"src-{version}" / code / name, f"{code}/{name}")
    (package / "package.json").write_text(json.dumps({"version": version, "dictionaries": {
        c: {"file": f"{c}.tar.gz", "folder_year": y} for c, y in (("aaa", 2020), ("bbb", 2022))}}), encoding="utf-8")
    (package / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(package.iterdir())), encoding="utf-8")
    return package


@pytest.fixture
def work(tmp_path: Path) -> Path:
    for folder in ("AAAScan/2020", "BBBScan/2022"):
        write(tmp_path / "scans" / folder, {
            "web/index.php": "old", "web/pdfpages/1.pdf": "scan", "downloads/book.pdf": "book",
            "downloads/x.zip": "old", "pywork/x.xml": "server file"})
    make_package(tmp_path, "v1", {"web/index.php": "1", "web/only1.php": "1", "downloads/x.zip": "1", "pywork/x.xml": "1"})
    make_package(tmp_path, "v2", {"web/index.php": "2", "downloads/x.zip": "2"})
    return tmp_path


def run(work: Path, command: str, version: str = "v1", *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), command, "--package", str(work / version), "--scans", str(work / "scans"),
                           "--store", str(work / "store"), *extra], capture_output=True, text=True, timeout=60)


def test_plan_changes_nothing(work: Path) -> None:
    before = tree(work / "scans")
    r = run(work, "plan")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "aaa: 3 files from the package, 2 kept (downloads/book.pdf, web/pdfpages/1.pdf), 0 removed" in r.stdout
    assert tree(work / "scans") == before
    assert not (work / "store").exists()


def test_install_replaces_and_keeps_and_undo_restores(work: Path) -> None:
    before = tree(work / "scans")
    r = run(work, "install")
    assert r.returncode == 0, r.stdout + r.stderr
    assert tree(work / "scans" / "AAAScan" / "2020") == {
        "web/index.php": "1", "web/only1.php": "1", "web/pdfpages/1.pdf": "scan",
        "downloads/x.zip": "1", "downloads/book.pdf": "book", "pywork/x.xml": "server file"}
    assert run(work, "undo").returncode == 0
    assert tree(work / "scans") == before
    assert run(work, "undo").returncode == 1
    assert run(work, "install").returncode == 0


def test_the_next_package_removes_files_the_old_one_brought(work: Path) -> None:
    run(work, "install")
    first = tree(work / "scans")
    r = run(work, "install", "v2")
    assert "1 removed (web/only1.php)" in r.stdout
    now = tree(work / "scans" / "BBBScan" / "2022")
    assert "web/only1.php" not in now
    assert now["web/pdfpages/1.pdf"] == "scan"
    run(work, "undo")
    assert tree(work / "scans") == first


def test_undo_covers_only_the_last_installation(work: Path) -> None:
    run(work, "install")
    first = tree(work / "scans")
    run(work, "install", "v2", "--dict", "aaa")
    run(work, "undo")
    assert tree(work / "scans") == first


def test_a_damaged_package_is_refused(work: Path) -> None:
    before = tree(work / "scans")
    with (work / "v1" / "bbb.tar.gz").open("ab") as f:
        f.write(b"x")
    r = run(work, "install")
    assert r.returncode == 1
    assert "bbb.tar.gz is damaged" in r.stdout
    assert tree(work / "scans") == before


def test_a_missing_server_folder_stops_before_any_change(work: Path) -> None:
    (work / "scans" / "BBBScan").rename(work / "elsewhere")
    before = tree(work / "scans")
    assert run(work, "install").returncode == 1
    assert tree(work / "scans") == before


def arguments(work: Path, command: str) -> list[str]:
    return ["x", command, "--package", str(work / "v1"), "--scans", str(work / "scans"), "--store", str(work / "store")]


def test_a_failed_switch_puts_everything_back(work: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    before = tree(work / "scans")
    real = Path.rename

    def fail(self: Path, target: Path) -> Path:
        if self.as_posix().endswith("bbb/incoming/web"):
            raise OSError("disk error")
        return real(self, target)

    monkeypatch.setattr(Path, "rename", fail)
    monkeypatch.setattr(sys, "argv", arguments(work, "install"))
    assert server_package.main() == 1
    assert tree(work / "scans") == before


def test_a_disk_without_hard_links_stops_before_any_change(
        work: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    before = tree(work / "scans")

    def refuse(source: str, target: str) -> None:
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(os, "link", refuse)
    monkeypatch.setattr(sys, "argv", arguments(work, "install"))
    assert server_package.main() == 1
    assert "does not allow a hard link" in capsys.readouterr().out
    assert tree(work / "scans") == before


def test_undo_repairs_an_installation_that_was_killed(work: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    before = tree(work / "scans")
    real = Path.rename

    def killed(self: Path, target: Path) -> Path:
        if self.as_posix().endswith("bbb/incoming/web"):
            raise KeyboardInterrupt
        return real(self, target)

    monkeypatch.setattr(Path, "rename", killed)
    monkeypatch.setattr(sys, "argv", arguments(work, "install"))
    with pytest.raises(KeyboardInterrupt):
        server_package.main()
    monkeypatch.undo()
    assert tree(work / "scans") != before
    assert "Run undo first" in run(work, "install").stdout
    assert run(work, "undo").returncode == 0
    assert tree(work / "scans") == before


def test_a_link_to_scanned_pages_stays_a_link(work: Path) -> None:
    (work / "pages").mkdir()
    link = work / "scans" / "AAAScan" / "2020" / "web" / "pages"
    try:
        link.symlink_to(work / "pages", target_is_directory=True)
    except OSError:
        pytest.skip("this machine does not allow links")
    assert run(work, "install").returncode == 0
    assert os.readlink(link) == str(work / "pages")


def test_an_archive_cannot_write_outside_its_folder(work: Path) -> None:
    with tarfile.open(work / "bad.tar", "w") as tar:
        tar.add(work / "v1" / "package.json", "aaa/web/../../x")
    with tarfile.open(work / "bad.tar") as tar, pytest.raises(server_package.Stop):
        list(server_package.members(tar, "aaa"))
