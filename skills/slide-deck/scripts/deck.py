#!/usr/bin/env python3
"""Build a self-contained HTML slide deck from slide sections, and check it.

  deck.py build SOURCE -o OUT [--lang de]
  deck.py check DECK [--shots DIR] [--static]

Python standard library only. The rendered checks and screenshots use a local
Chrome, Chromium, or Edge in headless mode; without one they are skipped.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SHELL = SKILL / "assets" / "shell.html"
FONT = SKILL / "assets" / "fonts" / "InterVariable.woff2"

MAX_WORDS = 40
REMOTE = re.compile(r"^\s*(?:https?:)?//", re.IGNORECASE)
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)", re.IGNORECASE)
SRC_ATTR = re.compile(r"""(\bsrc\s*=\s*)(["'])(.*?)\2""", re.IGNORECASE | re.DOTALL)
HEADLINE = re.compile(r"<h([12])\b[^>]*>(.*?)</h\1>", re.IGNORECASE | re.DOTALL)
TAG = re.compile(r"<[^>]+>")
WORD = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*")
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "source", "track", "wbr"}

# Filler and template phrases. Matched at a word start, so stems catch inflections.
BANNED = [
    # English
    "seamless", "leverag", "unlock", "supercharg", "game-chang", "game chang",
    "cutting-edge", "cutting edge", "state-of-the-art", "best-in-class", "revolutioni",
    "empower", "synerg", "holistic", "next-gen", "innovative", "world-class",
    "in today's", "thank you", "questions?", "any questions", "key takeaways",
    "agenda", "deep dive", "dive into", "elevate", "streamline", "effortless",
    "not just", "delve",
    # German
    "nahtlos", "innovativ", "ganzheitlich", "mehrwert", "zukunftsfähig", "spannend",
    "vielen dank", "danke für", "fragen?", "noch fragen", "revolutionär", "bahnbrechend",
    "nächste level", "nächsten level", "game-changer", "synergie", "im zeitalter",
    "in der heutigen", "eintauchen", "auf einen blick", "das herzstück",
]
BANNED_RE = re.compile("|".join(r"(?<!\w)" + re.escape(p) for p in BANNED), re.IGNORECASE)


def fail(message: str) -> None:
    print(f"deck.py: {message}", file=sys.stderr)
    raise SystemExit(2)


# ---------------------------------------------------------------- build

def inline_images(source: str, base: Path) -> str:
    def replace(match: re.Match) -> str:
        prefix, quote, value = match.groups()
        if value.startswith("data:"):
            return match.group(0)
        path = (base / html.unescape(value)).resolve()
        if not path.is_file():
            fail(f"image not found: {value} (looked for {path})")
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"{prefix}{quote}data:{mime};base64,{data}{quote}"

    return SRC_ATTR.sub(replace, source)


def remote_resources(text: str) -> list[str]:
    found = [m.group(3) for m in SRC_ATTR.finditer(text) if REMOTE.match(m.group(3))]
    found += [u for u in CSS_URL.findall(text) if REMOTE.match(u)]
    return found


def build(args: argparse.Namespace) -> int:
    source_path = Path(args.source)
    source = source_path.read_text(encoding="utf-8")
    remote = remote_resources(source)
    if remote:
        fail("decks must be self-contained; download or remove: " + ", ".join(remote))
    if not re.fullmatch(r"[a-z]{2}(-[A-Z]{2})?", args.lang):
        fail(f"--lang must look like 'de' or 'en-GB', got {args.lang!r}")
    headline = HEADLINE.search(source)
    if not headline:
        fail("the source has no <h1> or <h2> headline")
    title = html.escape(html.unescape(TAG.sub("", headline.group(2))).strip())
    slides = inline_images(source, source_path.parent)
    font = base64.b64encode(FONT.read_bytes()).decode("ascii")
    deck = (SHELL.read_text(encoding="utf-8")
            .replace("{{LANG}}", args.lang)
            .replace("{{TITLE}}", " ".join(title.split()))
            .replace("{{FONT}}", font)
            .replace("{{SLIDES}}", slides.strip()))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(deck, encoding="utf-8")
    print(f"Built {output} ({output.stat().st_size // 1024} KB)")
    return 0


# ---------------------------------------------------------------- check

class Slide:
    def __init__(self, classes: list[str]) -> None:
        self.classes = classes
        self.headline = ""
        self.body: list[str] = []
        self.notes: list[str] = []
        self.visuals = 0
        self.missing_alt = 0
        self.remote: list[str] = []

    @property
    def appendix(self) -> bool:
        return "appendix" in self.classes


class DeckParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.slides: list[Slide] = []
        self.remote: list[str] = []  # outside any slide, e.g. in <head>
        self.stack: list[str] = []
        self.slide: Slide | None = None
        self.slide_depth = 0
        self.headline_depth = 0
        self.notes_depth = 0
        self.svg_depth = 0
        self.skip_depth = 0  # <script>, <style>
        self.in_style = False

    def note_remote(self, value: str) -> None:
        (self.slide.remote if self.slide else self.remote).append(value)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        for name in ("src", "srcset"):
            if REMOTE.match(values.get(name, "")):
                self.note_remote(values[name])
        if tag == "link" and REMOTE.match(values.get("href", "")):
            self.note_remote(values["href"])
        for url in CSS_URL.findall(values.get("style", "")):
            if REMOTE.match(url):
                self.note_remote(url)

        if tag not in VOID:
            self.stack.append(tag)
        depth = len(self.stack)
        classes = values.get("class", "").split()
        if tag == "section" and "slide" in classes and self.slide is None:
            self.slide = Slide(classes)
            self.slides.append(self.slide)
            self.slide_depth = depth
        elif tag in ("script", "style") and not self.skip_depth:
            self.skip_depth = depth
            self.in_style = tag == "style"
        if not self.slide:
            return
        if tag in ("h1", "h2") and not self.slide.headline and not self.headline_depth:
            self.headline_depth = depth
        elif tag == "aside" and "notes" in classes and not self.notes_depth:
            self.notes_depth = depth
        elif tag == "img" and not self.notes_depth:
            self.slide.visuals += 0 if self.svg_depth else 1
            if not values.get("alt", "").strip():
                self.slide.missing_alt += 1
        elif tag == "svg" and not self.svg_depth:
            self.svg_depth = depth
            self.slide.visuals += 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag not in self.stack:
            return
        while self.stack:
            depth = len(self.stack)
            closed = self.stack.pop()
            if depth == self.skip_depth:
                self.skip_depth, self.in_style = 0, False
            if depth == self.headline_depth:
                self.headline_depth = 0
            if depth == self.notes_depth:
                self.notes_depth = 0
            if depth == self.svg_depth:
                self.svg_depth = 0
            if depth == self.slide_depth:
                self.slide, self.slide_depth = None, 0
            if closed == tag:
                break

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            if self.in_style:
                for url in CSS_URL.findall(data):
                    if REMOTE.match(url):
                        self.note_remote(url)
            return
        if not self.slide:
            return
        if self.notes_depth:
            self.slide.notes.append(data)
        elif self.headline_depth:
            self.slide.headline += data
        else:
            self.slide.body.append(data)


def static_problems(slides: list[Slide], remote: list[str]) -> list[str]:
    problems = [f"deck [external]: remote resource {url}" for url in remote]
    if not slides:
        return problems + ["deck [slides]: no <section class=\"slide\"> found"]
    seen_appendix = False
    for number, slide in enumerate(slides, 1):
        where = f"slide {number}"
        body = " ".join(" ".join(slide.body).split())
        notes = " ".join(" ".join(slide.notes).split())
        headline = " ".join(slide.headline.split())
        if not headline:
            problems.append(f"{where} [headline]: no <h1> or <h2> headline")
        if slide.appendix:
            seen_appendix = True
        else:
            if seen_appendix:
                problems.append(f"{where} [appendix]: appendix slides go after the closing slide")
            if not notes:
                problems.append(f"{where} [notes]: no speaker notes (<aside class=\"notes\">)")
            words = len(WORD.findall(body))
            if words > MAX_WORDS:
                problems.append(f"{where} [words]: {words} words besides the headline "
                                f"(at most {MAX_WORDS}); move detail into the notes")
        limit = 2 if "compare" in slide.classes else 1
        if slide.visuals > limit:
            problems.append(f"{where} [visual]: {slide.visuals} visuals (at most {limit})")
        if slide.missing_alt:
            problems.append(f"{where} [alt]: {slide.missing_alt} image(s) without alt text")
        for url in slide.remote:
            problems.append(f"{where} [external]: remote resource {url}")
        hits = sorted({m.group(0).lower() for m in BANNED_RE.finditer(f"{headline} {body}")})
        if hits:
            problems.append(f"{where} [banned]: filler or template phrase: {', '.join(hits)}")
        if EMOJI.search(f"{headline} {body} {notes}"):
            problems.append(f"{where} [emoji]: emoji or pictographic symbols")
    main = [s for s in slides if not s.appendix]
    if main and "ask" not in main[-1].classes:
        problems.append("deck [close]: the last main slide must be an ask slide "
                        "(the decision or next step)")
    return problems


def find_chrome() -> str | None:
    configured = os.environ.get("CHROME_PATH")
    if configured:
        return configured if Path(configured).is_file() else None
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "chrome", "microsoft-edge", "msedge"):
        path = shutil.which(name)
        if path:
            return path
    mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return str(mac) if mac.is_file() else None


def run_chrome(chrome: str, profile: str, url: str, *extra: str) -> str:
    command = [chrome, "--headless=new", "--disable-gpu", "--no-first-run",
               "--no-default-browser-check", "--hide-scrollbars", "--mute-audio",
               "--window-size=1920,1080", f"--user-data-dir={profile}",
               "--virtual-time-budget=10000", *extra, url]
    result = subprocess.run(command, capture_output=True, text=True, timeout=120, check=False)
    if result.returncode != 0:
        fail(f"{Path(chrome).name} failed: {result.stderr.strip()[-400:]}")
    return result.stdout


def rendered_problems(deck: Path, count: int, chrome: str, shots: Path | None) -> list[str]:
    uri = deck.resolve().as_uri()
    with tempfile.TemporaryDirectory(prefix="deck-chrome-") as profile:
        dom = run_chrome(chrome, profile, uri + "?check", "--dump-dom")
        match = re.search(r'data-check="([^"]*)"', dom)
        if not match:
            return ["deck [render]: the rendered check did not report; open the deck "
                    "in a browser and look for script errors"]
        problems = [f"slide {p['slide']} [{p['rule']}]: {p['detail']}"
                    for p in json.loads(html.unescape(match.group(1)))]
        if shots:
            shots.mkdir(parents=True, exist_ok=True)
            for number in range(1, count + 1):
                target = shots / f"slide-{number:02d}.png"
                run_chrome(chrome, profile, f"{uri}#{number}", f"--screenshot={target}")
    return problems


def check(args: argparse.Namespace) -> int:
    deck = Path(args.deck)
    parser = DeckParser()
    parser.feed(deck.read_text(encoding="utf-8"))
    parser.close()
    problems = static_problems(parser.slides, parser.remote)
    rendered = "skipped (--static)"
    if not args.static:
        chrome = find_chrome()
        if chrome:
            shots = Path(args.shots) if args.shots else None
            problems += rendered_problems(deck, len(parser.slides), chrome, shots)
            rendered = "ran" + (f"; screenshots in {shots}" if shots else "")
        else:
            rendered = "skipped: no Chrome, Chromium, or Edge found (set CHROME_PATH)"
    for problem in problems:
        print(f"FAIL {problem}")
    print(f"{len(parser.slides)} slides, {len(problems)} problem(s); rendered checks {rendered}")
    return 1 if problems else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    build_parser = commands.add_parser("build", help="assemble a self-contained deck")
    build_parser.add_argument("source", help="HTML file with <section class=\"slide\"> elements")
    build_parser.add_argument("-o", "--output", required=True, help="deck file to write")
    build_parser.add_argument("--lang", default="en", help="document language, e.g. de or en")
    check_parser = commands.add_parser("check", help="check a built deck")
    check_parser.add_argument("deck")
    check_parser.add_argument("--shots", help="directory for one 1920x1080 PNG per slide")
    check_parser.add_argument("--static", action="store_true",
                              help="skip the rendered checks and screenshots")
    args = parser.parse_args()
    return build(args) if args.command == "build" else check(args)


if __name__ == "__main__":
    sys.exit(main())
