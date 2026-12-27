"""Gives a finished version of the game to the launcher: packs and signs it, then publishes it in pavser/riftline.

    python -X utf8 Launcher/release.py v44.0 --windows Builds/Windows --linux Builds/Linux --mac Builds/Mac
    python -X utf8 Launcher/release.py v44.0 --publish

The first command stays on this computer: everything lands in Builds/launcher/v44.0. A system that is left out
keeps the version it has. The second one uploads the folder as a draft, compares every file with what GitHub
has received and only then opens the release. It can be repeated after a lost connection.
With --trial the release opens for a look only: its files can be downloaded and started, for example on
a Mac of GitHub, but launchers still see the version before it. --publish then gives it to players.

    --news FILE     the changelog with a section for this version, CHANGELOG.md unless told otherwise
    --key FILE      the signing key, ~/.riftline/launcher-key.pem unless told otherwise
    --tag NAME      the name of the release when it is not the version, for a system that comes later: v44.0-mac
    --new-launcher  take the launcher itself from Launcher/out as well, see Launcher/README.md

Needs gh with the right to write to pavser/riftline, and .NET SDK 10 or a ready riftline-pack beside the key.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

repo = "pavser/riftline"
latest = f"https://github.com/{repo}/releases/latest/download/"
here = Path(__file__).resolve().parent
args = argparse.ArgumentParser(usage=__doc__)
args.add_argument("version")
for system in "windows", "linux", "mac":
    args.add_argument(f"--{system}", type=Path)
args.add_argument("--news", type=Path, default=here.parent / "CHANGELOG.md")
args.add_argument("--key", type=Path, default=Path.home() / ".riftline/launcher-key.pem")
args.add_argument("--tag")
args.add_argument("--new-launcher", action="store_true")
args.add_argument("--publish", action="store_true")
args.add_argument("--trial", action="store_true")
args = args.parse_args()
if not re.fullmatch(r"v\d+\.\d+", args.version):
    sys.exit(f"Странная версия: {args.version}")
tag = args.tag or args.version
folder = here.parent / "Builds/launcher" / tag
ready = next(iter(args.key.parent.glob("riftline-pack*")), None)
pack = [ready] if ready else ["dotnet", "run", "-c", "Release", "--project", here / "Pack", "--"]


def run(*command, quiet=False):
    done = subprocess.run([str(c) for c in command], text=True, encoding="utf-8", stdout=subprocess.PIPE if quiet else None)
    if done.returncode:
        sys.exit(f"Не вышло: {' '.join(str(c) for c in command[:4])}")
    return done.stdout


def digest(path):
    whole = hashlib.sha256()
    with path.open("rb") as file:
        while part := file.read(1 << 20):
            whole.update(part)
    return "sha256:" + whole.hexdigest()


def goods():
    """What goes to players. The .json files are notes between the steps."""
    return sorted(p for p in folder.iterdir() if p.suffix in (".pack", ".plan", ".index") or p.name.startswith("RiftlineLauncher"))


def prepare():
    if not args.key.is_file():
        sys.exit(f"Нет ключа {args.key}. Он лежит на компьютере Павла.")
    builds = {"win-x64": args.windows, "linux-x64": args.linux, "osx": args.mac}
    if not any(builds.values()):
        sys.exit("Не указана ни одна сборка")
    for system, build in builds.items():
        if build:
            run(*pack, "add", folder, "game", system, args.version, build)
    if args.new_launcher:
        number = re.search("<Version>(.+?)</Version>", (here / "Directory.Build.props").read_text(encoding="utf-8"))[1]
        for system in "win-x64", "linux-x64", "osx-arm64", "osx-x64":
            run(*pack, "add", folder, "launcher", system, number, here / "out" / system)
        for file in (here / "out/download").iterdir():
            shutil.copy2(file, folder)
    else:
        # The link for new players leads to the latest release, so every release carries the launcher.
        run("gh", "release", "download", "--repo", repo, "--pattern", "RiftlineLauncher*", "--dir", folder, "--clobber")
    run(*pack, "seal", folder, tag, args.key, "--news", args.news, "--from", latest + "riftline.index")
    print(f"\nГотово к выпуску, наружу ещё ничего не ушло: {folder}")
    for file in goods():
        print(f"{file.stat().st_size / 1e6:8.1f} МБ  {file.name}")


def publish():
    files = goods() if folder.is_dir() else []
    if not any(f.name == "riftline.index" for f in files) or sum(f.name.startswith("RiftlineLauncher") for f in files) != 4:
        sys.exit(f"Выпуск не готов: {folder}")

    def release():
        """A draft has no address of its own yet, so it is looked for in the list."""
        found = json.loads(run("gh", "api", f"repos/{repo}/releases?per_page=100", quiet=True))
        return next((r for r in found if r["tag_name"] == tag), None)

    there = release()
    if there and not there["draft"] and not there["prerelease"]:
        sys.exit(f"{tag} уже выпущена. Выпущенное не меняем, нужна следующая версия.")
    if not there:
        run("gh", "release", "create", tag, "--repo", repo, "--draft", "--title", tag, "--notes",
            f"Игра ставится и обновляется через лаунчер, [скачать его можно здесь](https://github.com/{repo}#скачать). "
            "Остальные файлы он качает сам, вручную они не нужны.")
    has = {a["name"]: a for a in (release() or {}).get("assets", [])}
    for file in files:
        if has.get(file.name, {}).get("digest") != digest(file):
            print("загружаю", file.name, flush=True)
            run("gh", "release", "upload", tag, file, "--repo", repo, "--clobber")
    has = {a["name"]: a for a in release()["assets"]}
    wrong = [f.name for f in files if has.get(f.name, {}).get("digest") != digest(f)] + sorted(set(has) - {f.name for f in files})
    if wrong:
        sys.exit(f"На GitHub не то, что здесь: {', '.join(wrong)}. Выпуск остался черновиком.")
    if args.trial:
        run("gh", "release", "edit", tag, "--repo", repo, "--draft=false", "--prerelease")
        print(f"Открыта для проверки {tag}, файлов {len(files)}, все совпали. Игроки её ещё не видят.")
        return
    run("gh", "release", "edit", tag, "--repo", repo, "--draft=false", "--prerelease=false", "--latest")

    index = next(f for f in files if f.name == "riftline.index")
    for _ in range(30):
        with urllib.request.urlopen(latest + "riftline.index") as answer:
            if answer.read() == index.read_bytes():
                print(f"Выпущена {tag}, файлов {len(files)}, все совпали: https://github.com/{repo}/releases/tag/{tag}")
                return
        time.sleep(2)
    sys.exit("Выпуск открыт, но по ссылке последнего релиза пока прежний список. Проверь её через минуту.")


publish() if args.publish or args.trial else prepare()
