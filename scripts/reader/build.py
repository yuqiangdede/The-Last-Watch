"""Export the current novel and prepare its static Pages audio."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SCRIPT = Path(__file__).resolve().parent
ROOT = SCRIPT.parents[1]
LIVE = os.environ.get("READER_LIVE_URL", "").rstrip("/")


def source(path):
    return path.read_text(encoding="utf-8-sig")


def export(destination):
    texts = destination / "texts"
    texts.mkdir()
    catalog = {"prose": [], "volumes": [], "chapters": []}

    def add(group, key, title, body):
        content = (body.strip() + "\n").encode("utf-8")
        revision = hashlib.sha256(content).hexdigest()[:16]
        catalog[group].append({"id": key, "title": title, "revision": revision})
        (texts / f"{key}.txt").write_bytes(content)

    plot = ROOT / "03-剧情"
    plan = source(plot / "卷纲/卷大纲.md").split("## 各卷章段规划", 1)[1].split("## 维护准则", 1)[0]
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
        for path in (ROOT / "06-正文" / volume).glob("*.md"):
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
    return sorted(texts.glob("*.txt"))


def narration(text):
    text = re.sub(r"(?m)^\s*\|(?:\s*:?-+:?\s*\|)+\s*$|^\s*-{3,}\s*$", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"(?m)^\s*(?:#{1,6}|>|[-*]) +", "", text)
    text = re.sub(r"[*\x60]", "", text).replace("|", "，")
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())


def reuse(text_path, target, text):
    if not LIVE:
        return False
    try:
        with urlopen(f"{LIVE}/texts/{text_path.name}", timeout=15) as response:
            if response.read().decode("utf-8").replace("\r\n", "\n") != text:
                return False
        with urlopen(f"{LIVE}/audio/{target.name}", timeout=30) as response:
            if not response.headers.get_content_type().startswith("audio/"):
                return False
            target.write_bytes(response.read())
        if target.stat().st_size > 1000:
            return True
    except (OSError, URLError, UnicodeError):
        pass
    return False


def build_audio(text_path, directory, voice):
    text = source(text_path)
    target = directory / f"{text_path.stem}.mp3"
    if reuse(text_path, target, text):
        print(f"Reused {target.name}", flush=True)
        return
    with tempfile.TemporaryDirectory() as temp:
        wave = Path(temp) / "speech.wav"
        subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "piper", "--model", str(voice), "--output_file", str(wave)],
            input=narration(text), encoding="utf-8", check=True,
        )
        subprocess.run(
            ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(wave),
             "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "24k", str(target)],
            check=True,
        )
    if target.stat().st_size <= 1000:
        raise ValueError(f"Invalid audio: {target}")
    print(f"Generated {target.name}", flush=True)


if __name__ == "__main__":
    destination, voice = map(Path, sys.argv[1:])
    destination.mkdir()
    texts = export(destination)
    audio = destination / "audio"
    audio.mkdir()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda path: build_audio(path, audio, voice), texts))
    print(f"Published assets prepared for {len(texts)} entries.")
