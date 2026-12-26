#!/usr/bin/env python3
"""Install a dictionary package on the server, or undo the last installation.

    plan     check the package and say what would change; writes nothing
    install  check, unpack everything beside the site, then switch
    undo     put back what the last installation replaced

Each dictionary lives in <scans>/<CODE>Scan/<year>/. Only its web and downloads
folders are replaced. Files there that came from no package, such as scanned
pages, are kept. See docs/DICTIONARY_PACKAGE.md.

It switches by renaming, not with a symbolic link to a numbered folder: the
website code reads the folder year from its own real path.
Needs Python 3.6 or later and nothing else.
Prior-art: NEW - 26-12-2026: the server is updated today by building in place
(csl-pywork redo_cologne_all.sh), without a check or an undo; link-based deploy
tools do not fit for the reason above.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tarfile
from pathlib import Path

PARTS = ("web", "downloads")


class Stop(Exception):
    """The site was not changed, or was put back."""


def check(package):
    """Compare every file with SHA256SUMS and return the contents list."""
    sums = package / "SHA256SUMS"
    if not sums.is_file():
        raise Stop("no SHA256SUMS in {}".format(package))
    listed = dict(reversed(x.split("  ", 1)) for x in sums.read_text(encoding="utf-8").splitlines())
    contents_file = package / "package.json"
    if "package.json" not in listed or not contents_file.is_file():
        raise Stop("no package.json in {}".format(package))
    contents = json.loads(contents_file.read_text(encoding="utf-8"))
    for name in [d["file"] for d in contents["dictionaries"].values()]:
        if name not in listed:
            raise Stop("{} is not in SHA256SUMS".format(name))
    for name, want in listed.items():
        digest = hashlib.sha256()
        try:
            with (package / name).open("rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    digest.update(block)
        except OSError:
            raise Stop("{} is missing".format(name)) from None
        if digest.hexdigest() != want:
            raise Stop("{} is damaged: its checksum differs".format(name))
    return contents


def members(archive, code):
    """The web and downloads files of an archive, as (path without the code, member)."""
    for m in archive:
        parts = m.name.split("/")
        if not m.isfile() or parts[0] != code or len(parts) < 3 or ".." in parts:
            raise Stop("{}: unexpected entry {!r} in the archive".format(code, m.name))
        if parts[1] in PARTS:
            yield "/".join(parts[1:]), m


def files_below(folder, top):
    """Files and links below folder as paths that start with top. Links are not followed."""
    for here, dirs, files in os.walk(str(folder)):
        rel = Path(top) / Path(here).relative_to(folder)
        links = [d for d in dirs if os.path.islink(os.path.join(here, d))]
        for name in files + links:
            yield (rel / name).as_posix()


def make_folder(path, stop_at):
    """Create path; the web server must be able to read it whatever the umask is."""
    missing = []
    while path != stop_at and not path.is_dir():
        missing.append(path)
        path = path.parent
    for p in reversed(missing):
        p.mkdir()
        p.chmod(0o755)


def prepare(code, entry, package, scans, store, write):
    """Unpack one dictionary into the store and add the live files that must stay."""
    live = scans / "{}Scan".format(code.upper()) / str(entry["folder_year"])
    if not (live / "web").is_dir():
        raise Stop("{}: there is no folder {}".format(code, live / "web"))
    incoming = store / code / "incoming"
    packed = []
    with tarfile.open(str(package / entry["file"])) as archive:
        for name, m in members(archive, code):
            packed.append(name)
            if write:
                target = incoming / name
                make_folder(target.parent, store)
                with archive.extractfile(m) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                target.chmod(0o644)
    if not any(n.startswith("web/") for n in packed):
        raise Stop("{}: the archive has no web folder".format(code))
    known = store / code / "files.json"
    from_package = set(json.loads(known.read_text(encoding="utf-8"))) if known.is_file() else set()
    current = [n for part in PARTS for n in files_below(live / part, part)]
    keep = sorted(set(current) - set(packed) - from_package)
    dropped = sorted((set(current) & from_package) - set(packed))
    if write:
        for name in keep:
            target = incoming / name
            make_folder(target.parent, store)
            if (live / name).is_symlink():
                target.symlink_to(os.readlink(str(live / name)))
            else:
                try:
                    os.link(str(live / name), str(target))  # no copy: scanned pages are large
                except OSError as e:
                    raise Stop("{}: this disk or account does not allow a hard link to {} ({}). "
                               "Nothing was changed".format(code, live / name, e.strerror)) from e
        (incoming / "files.json").write_text(json.dumps(sorted(packed)), encoding="utf-8")
    print("{}: {} files from the package, {} kept{}, {} removed{}".format(
        code, len(packed), len(keep), examples(keep), len(dropped), examples(dropped)))
    return live


def examples(names):
    return " ({}{})".format(", ".join(names[:5]), ", ..." if len(names) > 5 else "") if names else ""


def places(code, live, store):
    """What is exchanged: (name, live path)."""
    return [("files.json", store / code / "files.json")] + [(p, live / p) for p in PARTS]


def put_back(code, live, store):
    """Undo the switch of one dictionary. Can be repeated after an interruption."""
    previous, undone = store / code / "previous", store / code / "undone"
    if not any((previous / p).is_dir() for p in PARTS):
        return False
    undone.mkdir(exist_ok=True)
    for name, path in places(code, live, store):
        if name == "files.json" or (previous / name).exists():
            if path.exists():
                path.rename(undone / name)
            if (previous / name).exists():
                (previous / name).rename(path)
    return True


def switch(code, live, store):
    incoming, previous = store / code / "incoming", store / code / "previous"
    previous.mkdir()
    for name, path in places(code, live, store):
        if (incoming / name).exists():
            if path.exists():
                path.rename(previous / name)
            (incoming / name).rename(path)


def clear(store, names):
    for folder in store.iterdir():
        for name in names:
            if (folder / name).is_dir():
                shutil.rmtree(str(folder / name))


def install(args):
    contents = check(args.package)
    wanted = args.dict or sorted(contents["dictionaries"])
    unknown = [c for c in wanted if c not in contents["dictionaries"]]
    if unknown:
        raise Stop("not in the package: {}".format(", ".join(unknown)))
    write = args.command == "install"
    if write:
        args.store.mkdir(parents=True, exist_ok=True)
        if args.store.stat().st_dev != args.scans.stat().st_dev:
            raise Stop("the store must be on the same disk as the site")
        state_file = args.store / "state.json"
        if state_file.is_file() and json.loads(state_file.read_text(encoding="utf-8"))["status"] == "switching":
            raise Stop("the last installation was interrupted. Run undo first")
        clear(args.store, ("incoming",))
    live = {c: prepare(c, contents["dictionaries"][c], args.package, args.scans, args.store, write) for c in wanted}
    if not write:
        print("package {}: {} dictionaries can be installed. Nothing was changed".format(contents["version"], len(live)))
        return
    clear(args.store, ("previous", "undone"))
    state = {"version": contents["version"], "status": "switching",
             "live": {c: str(p.relative_to(args.scans)) for c, p in live.items()}}
    state_file.write_text(json.dumps(state, indent=1), encoding="utf-8")
    try:
        for code, path in live.items():
            switch(code, path, args.store)
    except OSError as e:
        for code, path in live.items():
            put_back(code, path, args.store)
        state_file.write_text(json.dumps(dict(state, status="undone"), indent=1), encoding="utf-8")
        raise Stop("switching failed, the old site was put back: {}".format(e)) from e
    state_file.write_text(json.dumps(dict(state, status="installed"), indent=1), encoding="utf-8")
    print("package {} is installed: {} dictionaries".format(contents["version"], len(live)))


def undo(args):
    state_file = args.store / "state.json"
    if not state_file.is_file():
        raise Stop("nothing was installed from {}".format(args.store))
    state = json.loads(state_file.read_text(encoding="utf-8"))
    if state["status"] == "undone":
        raise Stop("the last installation is already undone")
    done = [c for c, p in state["live"].items() if put_back(c, args.scans / p, args.store)]
    state_file.write_text(json.dumps(dict(state, status="undone"), indent=1), encoding="utf-8")
    print("package {} is undone: {} dictionaries put back".format(state["version"], len(done)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("plan", "install", "undo"))
    ap.add_argument("--package", type=Path, help="folder with the unpacked package (plan and install)")
    ap.add_argument("--scans", type=Path, required=True, help="folder that holds MWScan, PWGScan, ...")
    ap.add_argument("--store", type=Path, required=True,
                    help="folder for the undo copy: on the same disk, outside the public site")
    ap.add_argument("--dict", nargs="+", help="only these dictionaries, such as mw pwg")
    args = ap.parse_args()
    if args.command != "undo" and not args.package:
        ap.error("--package is needed")
    try:
        if not args.scans.is_dir():
            raise Stop("there is no folder {}".format(args.scans))
        (undo if args.command == "undo" else install)(args)
    except Stop as e:
        print("STOP  {}".format(e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
