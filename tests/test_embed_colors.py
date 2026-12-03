#!/usr/bin/env python3
"""embed_colors.py 프리셋과 hex 처리 확인"""
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import embed_colors  # noqa: E402


class PresetTest(unittest.TestCase):
    def test_members_are_all_here(self):
        ids = [p["id"] for p in embed_colors.PRESETS]
        expected = [
            "yuni", "huya", "hina", "mashiro", "lize", "tabi", "shibuki", "rin",
            "nana", "riko", "toa", "rang", "hiyori", "mary", "gangji",
        ]
        self.assertEqual(ids, expected)

    def test_colors_of_known_members(self):
        colors = {p["id"]: p["color"] for p in embed_colors.PRESETS}
        self.assertEqual(colors["tabi"], "#a9e5ff")
        self.assertEqual(colors["lize"], "#7d3635")
        self.assertEqual(colors["hina"], "#d0a382")
        self.assertEqual(colors["shibuki"], "#d7c6e8")
        self.assertEqual(colors["huya"], "#5c457f")
        self.assertEqual(colors["yuni"], "#ad97f3")
        self.assertEqual(colors["gangji"], "#8182b8")

    def test_every_color_is_hex(self):
        for preset in embed_colors.PRESETS:
            self.assertRegex(preset["color"], r"^#[0-9a-fA-F]{6}$", preset["id"])

    def test_id_name_and_alias_all_work(self):
        for preset in embed_colors.PRESETS:
            expected = int(preset["color"].lstrip("#"), 16)
            self.assertEqual(embed_colors.parse_color(preset["id"]), expected, preset["id"])
            self.assertEqual(embed_colors.parse_color(preset["name"]), expected, preset["name"])
            for alias in preset["aliases"]:
                self.assertEqual(embed_colors.parse_color(alias), expected, alias)

    def test_input_is_forgiving(self):
        for value in ["tabi", "TABI", " Tabi ", "아라하시 타비", "아라하시타비", "타비", "Arahashi Tabi"]:
            self.assertEqual(embed_colors.parse_color(value), 0xA9E5FF, value)

    def test_default_names(self):
        for value in ["default", "기본", "기본색", "DEFAULT"]:
            self.assertEqual(embed_colors.parse_color(value), embed_colors.DEFAULT_COLOR, value)

    def test_aliases_never_point_to_two_colors(self):
        seen = {}
        for preset in embed_colors.PRESETS:
            for alias in [preset["id"], preset["name"], *preset["aliases"]]:
                key = embed_colors._key(alias)
                if key in seen:
                    self.assertEqual(seen[key], preset["color"], key)
                seen[key] = preset["color"]

    def test_unknown_name_falls_back(self):
        self.assertEqual(embed_colors.parse_color("모르는이름"), embed_colors.DEFAULT_COLOR)
        self.assertEqual(embed_colors.parse_color("없는멤버", 0x112233), 0x112233)
        self.assertIsNone(embed_colors.preset_color("없는멤버"))


class HexTest(unittest.TestCase):
    def test_hex_unchanged(self):
        cases = {
            "#5EC6D8": 0x5EC6D8,
            "5EC6D8": 0x5EC6D8,
            "#5ec6d8": 0x5EC6D8,
            "0x5EC6D8": 0x5EC6D8,
            "0X5EC6D8": 0x5EC6D8,
            " #5EC6D8 ": 0x5EC6D8,
            "#abc": 0xAABBCC,
            "abc": 0xAABBCC,
            "#ffffff": 0xFFFFFF,
            "#000000": 0x000000,
        }
        for value, expected in cases.items():
            self.assertEqual(embed_colors.parse_color(value), expected, value)

    def test_bad_values_fall_back(self):
        for value in ["", "   ", None, "보라색", "#12345G", "##", "rgb(1,2,3)"]:
            self.assertEqual(embed_colors.parse_color(value), embed_colors.DEFAULT_COLOR, repr(value))
        self.assertEqual(embed_colors.parse_color("nope", 0xABCDEF), 0xABCDEF)


class ReadmeTest(unittest.TestCase):
    """README 색 표가 PRESETS 와 같은지 확인합니다."""

    def read_rows(self):
        path = os.path.join(ROOT, "README.md")
        rows = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
                if len(cells) >= 3 and re.fullmatch(r"#[0-9a-fA-F]{6}", cells[-1]):
                    rows.append(cells)
        return rows

    def test_table_lists_every_preset(self):
        rows = self.read_rows()
        hexes = [row[-1].lower() for row in rows]
        for preset in embed_colors.PRESETS:
            self.assertIn(preset["color"].lower(), hexes, preset["id"])
        self.assertIn(embed_colors.DEFAULT_HEX.lower(), hexes)

    def test_table_names_match(self):
        rows = {row[-1].lower(): row for row in self.read_rows()}
        for preset in embed_colors.PRESETS:
            cells = rows[preset["color"].lower()]
            text = " ".join(cells)
            self.assertIn(preset["name"], text, preset["id"])
            self.assertIn(preset["id"], text, preset["id"])


if __name__ == "__main__":
    unittest.main()
