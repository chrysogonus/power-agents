#!/usr/bin/env python3
"""Tests for the slide-deck skill's build and check script."""

from __future__ import annotations

import base64
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "slide-deck" / "scripts" / "deck.py"
sys.dont_write_bytecode = True  # keep the installed skill folder free of caches
sys.path.insert(0, str(SCRIPT.parent))
import deck  # noqa: E402

# A 1x1 PNG, enough to prove images are inlined.
PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)

GOOD = """
<section class="slide title">
  <h1>Applicants finish Wohngeld in ten minutes instead of forty</h1>
  <aside class="notes">Open with the result.</aside>
</section>
<section class="slide visual">
  <h2>Most time went into retyping data the office already had</h2>
  <div class="body">
    <figure><img src="images/flow.png" alt="Old application flow with three retyping steps"></figure>
  </div>
  <aside class="notes">Walk through the three retyping steps.</aside>
</section>
<section class="slide ask">
  <h2>We need your approval to start the pilot in March</h2>
  <div class="body"><p>Decision today: pilot in two districts.</p></div>
  <aside class="notes">Ask for the decision.</aside>
</section>
<section class="slide appendix">
  <h2>How the data reaches the form</h2>
  <div class="body"><p>Backup detail for technical questions.</p></div>
</section>
"""

BAD = """<!doctype html><html lang="en"><body>
<section class="slide title">
  <h1>A seamless new experience</h1>
</section>
<section class="slide split">
  <h2>Many words</h2>
  <p>""" + " ".join(["word"] * 60) + """</p>
  <img src="https://example.com/stock.jpg">
  <aside class="notes">Too much.</aside>
</section>
<section class="slide statement">
  <h2>Thank you</h2>
  <aside class="notes">Questions?</aside>
</section>
</body></html>
"""


def chrome_available() -> bool:
    return deck.find_chrome() is not None


class SlideDeckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temporary_directory.name)
        self.source_dir = self.directory / "wohngeld"
        (self.source_dir / "images").mkdir(parents=True)
        (self.source_dir / "images" / "flow.png").write_bytes(PIXEL)
        self.source = self.source_dir / "source.html"
        self.source.write_text(GOOD, encoding="utf-8")
        self.output = self.directory / "wohngeld.html"

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def run_script(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True, text=True, timeout=180, check=False,
        )

    def build(self) -> subprocess.CompletedProcess:
        return self.run_script("build", str(self.source), "-o", str(self.output),
                               "--lang", "de")

    def test_build_makes_a_self_contained_deck(self) -> None:
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        html = self.output.read_text(encoding="utf-8")
        self.assertNotIn("{{", html)
        self.assertIn('<html lang="de">', html)
        self.assertIn("data:font/woff2;base64,", html)
        self.assertIn("data:image/png;base64,", html)
        self.assertNotIn('src="images/', html)
        self.assertIn("<title>Applicants finish Wohngeld in ten minutes instead of forty</title>",
                      html)

    def test_build_refuses_remote_resources(self) -> None:
        self.source.write_text(GOOD.replace("images/flow.png", "https://example.com/a.png"),
                               encoding="utf-8")
        result = self.build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("https://example.com/a.png", result.stderr)
        self.assertFalse(self.output.exists())

    def test_build_reports_a_missing_image(self) -> None:
        self.source.write_text(GOOD.replace("flow.png", "missing.png"), encoding="utf-8")
        result = self.build()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing.png", result.stderr)

    def test_static_check_passes_a_good_deck(self) -> None:
        self.assertEqual(self.build().returncode, 0)
        result = self.run_script("check", str(self.output), "--static")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_static_check_names_every_broken_rule(self) -> None:
        bad = self.directory / "bad.html"
        bad.write_text(BAD, encoding="utf-8")
        result = self.run_script("check", str(bad), "--static")
        self.assertEqual(result.returncode, 1)
        out = result.stdout
        self.assertIn("slide 1 [notes]", out)
        self.assertIn("slide 1 [banned]", out)  # "seamless"
        self.assertIn("slide 2 [words]", out)
        self.assertIn("slide 2 [external]", out)
        self.assertIn("slide 2 [alt]", out)
        self.assertIn("slide 3 [banned]", out)  # "Thank you", "Questions?"
        self.assertIn("[close]", out)

    def test_static_check_flags_emoji(self) -> None:
        bad = self.directory / "emoji.html"
        bad.write_text(GOOD.replace("Open with the result.", "Open with the result \U0001F680"),
                       encoding="utf-8")
        result = self.run_script("check", str(bad), "--static")
        self.assertEqual(result.returncode, 1)
        self.assertIn("slide 1 [emoji]", result.stdout)

    @unittest.skipUnless(chrome_available(), "Chrome or Chromium not installed")
    def test_rendered_check_takes_one_screenshot_per_slide(self) -> None:
        self.assertEqual(self.build().returncode, 0)
        shots = self.directory / "shots"
        result = self.run_script("check", str(self.output), "--shots", str(shots))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(sorted(shots.glob("slide-*.png"))), 4)

    @unittest.skipUnless(chrome_available(), "Chrome or Chromium not installed")
    def test_rendered_check_flags_overflow(self) -> None:
        long_text = "<p>" + "Zeile<br>" * 40 + "</p>"
        self.source.write_text(GOOD.replace("<p>Decision today: pilot in two districts.</p>",
                                            long_text), encoding="utf-8")
        self.assertEqual(self.build().returncode, 0)
        result = self.run_script("check", str(self.output))
        self.assertEqual(result.returncode, 1)
        self.assertIn("slide 3 [overflow]", result.stdout)


if __name__ == "__main__":
    unittest.main()
