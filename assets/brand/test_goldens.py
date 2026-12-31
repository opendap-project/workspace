"""Golden tests of the OpenDAP project's marks: every generated file is byte-identical to the committed one.

The engine and the tokens come from Blackbird's pinned ui export (component.toml); without it (a blackbird
checkout at the pinned tag through odw), every test is skipped and says why. The mark and the
construction drawing need nothing else; the wordmark and the lockups need IBM Plex Sans 1.1.0 SemiBold
(ibm-plex-sans, fonts/complete/otf, https://github.com/IBM/plex): set ODAP_PLEX_SANS_OTF to that folder,
or those tests are skipped.

Run: python3 -m unittest assets/brand/test_goldens.py
"""
import os
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate  # noqa: E402

try:
    logo, mark = generate.load_engine()
    import colours
    ENGINE_ERROR = None
except Exception as e:  # noqa: BLE001 - the reason is reported by the skip
    ENGINE_ERROR = str(e)

needs_engine = unittest.skipIf(ENGINE_ERROR, f"Blackbird's pinned ui export: {ENGINE_ERROR}")
PLEX = os.environ.get("ODAP_PLEX_SANS_OTF")
needs_plex = unittest.skipUnless(PLEX and pathlib.Path(PLEX, "IBMPlexSans-SemiBold.otf").exists(),
                                 "set ODAP_PLEX_SANS_OTF to the IBM Plex Sans 1.1.0 OTF folder")


@needs_engine
class Goldens(unittest.TestCase):
    def test_mark_in_each_colour(self):
        for colour, fill in colours.LOGO.items():
            with self.subTest(colour):
                self.assertEqual(mark.svg(fill), (HERE / "svg" / f"opendap-mark-{colour}.svg").read_text())

    def test_construction_drawing(self):
        self.assertEqual(mark.construction(), (HERE / "opendap-mark-construction.svg").read_text())

    @needs_plex
    def test_every_mark(self):
        files = logo.outputs(PLEX)
        self.assertTrue(files)
        for rel, text in files.items():
            with self.subTest(rel):
                self.assertEqual(text, (HERE / rel).read_text(), rel)

    def test_every_svg_is_generated(self):
        committed = {p.relative_to(HERE).as_posix() for p in (HERE / "svg").glob("*.svg")}
        expected = {f"svg/opendap-{form}-{c}.svg" for form in ("mark", "wordmark", "vertical")
                    for c in colours.LOGO if c != "accent" or form == "mark"}
        self.assertEqual(committed, expected)

    def test_logo_colours_come_from_the_tokens(self):
        self.assertEqual(colours.LOGO, {"light": "#F5F6F4", "dark": "#111315", "accent": "#FF6A2A", "current": "currentColor"})


if __name__ == "__main__":
    unittest.main()
