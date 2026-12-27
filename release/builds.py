"""Unpacks the archives of a version and refuses what players could not start or play together.

    python release/builds.py v46.0 archives builds

archives has Riftline-v46.0.zip, Riftline-v46.0-linux.tar.gz and Riftline-v46.0-macos.tar.gz, the same files as
in the release of the game. builds gets windows, linux and mac, ready for release.py.
"""
import hashlib
import plistlib
import re
import sys
import tarfile
import zipfile
from pathlib import Path

if len(sys.argv) != 4 or not re.fullmatch(r"v\d+\.\d+", sys.argv[1]):
    sys.exit(__doc__)
version, archives, builds = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
systems = {
    "windows": (f"Riftline-{version}.zip", "Riftline.exe", "Riftline_Data"),
    "linux": (f"Riftline-{version}-linux.tar.gz", "Riftline.x86_64", "Riftline_Data"),
    "mac": (f"Riftline-{version}-macos.tar.gz", "Riftline.app", "Riftline.app/Contents/Resources/Data"),
}
wanted, given = {name for name, _, _ in systems.values()}, {p.name for p in archives.iterdir()}
if wanted != given:
    sys.exit(f"Нужны ровно три архива. Не хватает: {', '.join(sorted(wanted - given)) or 'всё есть'}. "
             f"Лишние: {', '.join(sorted(given - wanted)) or 'нет'}.")

news, balance = {}, {}
for system, (archive, program, data) in systems.items():
    to = builds / system
    if archive.endswith(".zip"):
        with zipfile.ZipFile(archives / archive) as file:
            file.extractall(to)
    else:
        with tarfile.open(archives / archive) as file:
            file.extractall(to, filter="data")
    # Archives for Linux and Mac hold one folder with everything in it.
    inside = list(to.iterdir())
    if not (to / program).exists() and len(inside) == 1 and inside[0].is_dir():
        inside[0].rename(builds / "inner")
        to.rmdir()
        (builds / "inner").rename(to)
    if not (to / program).exists():
        sys.exit(f"{archive}: внутри нет {program}")
    news[system] = (to / "CHANGELOG.md").read_text(encoding="utf-8")
    balance[system] = (to / data / "StreamingAssets/balance.json").read_text(encoding="utf-8")
    first = re.search(r"^## +(.+)", news[system], re.MULTILINE)
    if not first or first[1].split()[0] != version:
        sys.exit(f"{archive}: в CHANGELOG.md сверху стоит «{first and first[1]}», а не {version}. Это другая сборка.")

# Line ends differ between systems, the text must not.
if len(set(news.values())) > 1 or len(set(balance.values())) > 1:
    sys.exit("Архивы собраны из разных версий: у систем не совпадает CHANGELOG.md или balance.json. Вместе они не сыграют.")

# A Mac with Apple silicon calls a program damaged when it has no signature or was changed after signing.
contents = builds / "mac/Riftline.app/Contents"
seal = contents / "_CodeSignature/CodeResources"
if not seal.is_file():
    sys.exit("Сборка для Mac не подписана. Её подписывает Tools/PackMac.py.")
sealed = plistlib.loads(seal.read_bytes())["files2"]
for name, entry in sealed.items():
    if "hash2" in entry and hashlib.sha256((contents / name).read_bytes()).digest() != entry["hash2"]:
        sys.exit(f"Сборку для Mac меняли после подписи: {name}")
if unknown := [n for n in (p.relative_to(contents).as_posix() for p in (contents / "Resources").rglob("*") if p.is_file()) if n not in sealed]:
    sys.exit(f"В сборку для Mac добавили файлы после подписи: {', '.join(unknown[:5])}")
print(f"{version}: три сборки на месте, из одной версии, подпись Mac целая")
