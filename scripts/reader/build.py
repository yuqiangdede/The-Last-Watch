"""Export the current novel and retain matching audio from the original site."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys

SCRIPT = Path(__file__).resolve().parent
ROOT = SCRIPT.parents[1]


def source(path):
    return path.read_text(encoding="utf-8-sig")


def export(destination, legacy):
    texts = destination / "texts"
    texts.mkdir()
    audio = destination / "audio"
    audio.mkdir()
    catalog = {"prose": [], "volumes": [], "chapters": []}

    def add(group, key, title, body):
        content = (body.strip() + "\n").encode("utf-8")
        revision = hashlib.sha256(content).hexdigest()[:16]
        previous_text = legacy / "texts" / f"{key}.txt"
        previous_audio = legacy / "audio" / f"{key}.mp3"
        has_audio = (
            previous_text.is_file()
            and previous_audio.is_file()
            and source(previous_text).encode("utf-8") == content
        )
        if has_audio:
            shutil.copyfile(previous_audio, audio / previous_audio.name)
        catalog[group].append({
            "id": key, "title": title, "revision": revision, "hasAudio": has_audio,
        })
        (texts / f"{key}.txt").write_bytes(content)


    plot = ROOT / "03-剧情"
    outline_text = source(plot / "卷纲/卷大纲.md")
    plan = re.split(r"^## 各卷(?:现行设计|章段规划)\s*$", outline_text, maxsplit=1, flags=re.M)
    if len(plan) != 2:
        raise ValueError("No current volume outline heading")
    plan = re.split(r"^## ", plan[1], maxsplit=1, flags=re.M)[0]
    volumes = re.split(r"^### (第[一二三四五六七八九十]+卷：[^\n]+)\n", plan, flags=re.M)
    if len(volumes) < 3:
        raise ValueError("No volume sections found")
    for number, (title, body) in enumerate(zip(volumes[1::2], volumes[2::2]), 1):
        add("volumes", f"volume-{number:02}", title, body)
        volume = title.split("：", 1)[0]
        outline = plot / "章大纲" / f"第{number:02}卷.md"
        if outline.is_file():
            heading, _, body = source(outline).partition("\n")
            add("chapters", f"outline-{number:02}", heading.lstrip("# "), body)
        chapters = []
        compact = ROOT / "06-正文-精简版" / volume
        prose_source = compact if compact.is_dir() else ROOT / "06-正文" / volume
        for path in prose_source.glob("*.md"):
            match = re.match(r"^(?:第(\d+)章|插章(\d+))", path.stem)
            if match:
                chapters.append((int(match[1] or match[2]), bool(match[2]), path))
        for position, insert, path in sorted(chapters, key=lambda item: (item[0], item[1], item[2].name)):
            heading, _, body = source(path).partition("\n")
            if not heading.startswith("# ") or not body.strip():
                raise ValueError(f"Invalid chapter: {path}")
            suffix = "-insert" if insert else ""
            key = f"prose-{number:02}-{position:03}{suffix}"
            if (texts / f"{key}.txt").exists():
                raise ValueError(f"Duplicate chapter slot: {path}")
            add("prose", key, f"{volume} · {heading[2:].strip()}", body)
    if not all(catalog.values()):
        raise ValueError("The site needs prose, volume outlines and chapter outlines")
    (destination / "catalog.js").write_text(
        "const catalog = " + json.dumps(catalog, ensure_ascii=False) + ";\n", encoding="utf-8"
    )
    for name in ("index.html", "reader.css", "reader.js"):
        shutil.copyfile(SCRIPT / name, destination / name)
    (destination / ".nojekyll").touch()
    print(f"Exported {sum(map(len, catalog.values()))} texts and retained {len(list(audio.glob('*.mp3')))} existing tracks.")


if __name__ == "__main__":
    destination, legacy = map(Path, sys.argv[1:])
    destination.mkdir()
    export(destination, legacy)
