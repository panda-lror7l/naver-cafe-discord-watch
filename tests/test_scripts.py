#!/usr/bin/env python3
"""카페·치지직 봇 스크립트가 색 프리셋을 쓰는지 확인"""
import importlib.util
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import embed_colors  # noqa: E402

ARTICLE = {
    "id": "123",
    "subject": "테스트 글",
    "nickname": "타비",
    "writer_id": "",
    "menu": "공지",
    "written": None,
    "image": None,
    "url": "https://cafe.naver.com/mycafe/123",
}

LIVE = {
    "channel_id": "abc123",
    "title": "테스트 방송",
    "channel_name": "아라하시 타비",
    "category": "저챗",
    "viewers": 12,
    "open_date": "",
    "channel_image": "",
    "thumb": None,
}


def load(relpath, name):
    path = os.path.join(ROOT, relpath)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class CafeScriptTest(unittest.TestCase):
    def setUp(self):
        self.modules = {
            "webhook": load("webhook/cafe_watch.py", "cafe_watch_webhook"),
            "bot": load("bot/cafe_watch.py", "cafe_watch_bot"),
        }
        for module in self.modules.values():
            module.SHOW_PREVIEW = False

    def embed_color(self, name, value):
        module = self.modules[name]
        module.EMBED_COLOR = value
        return module.build_embed(dict(ARTICLE))["color"]

    def test_member_name(self):
        self.assertEqual(self.embed_color("webhook", "tabi"), 0xA9E5FF)
        self.assertEqual(self.embed_color("bot", "tabi"), 0xA9E5FF)

    def test_korean_name(self):
        self.assertEqual(self.embed_color("webhook", "아카네 리제"), 0x7D3635)
        self.assertEqual(self.embed_color("bot", "시라유키 히나"), 0xD0A382)

    def test_hex_still_works(self):
        for name in self.modules:
            self.assertEqual(self.embed_color(name, "#5EC6D8"), 0x5EC6D8)
            self.assertEqual(self.embed_color(name, "#abc"), 0xAABBCC)

    def test_bad_value_uses_default(self):
        for name in self.modules:
            self.assertEqual(self.embed_color(name, "없는색"), embed_colors.DEFAULT_COLOR)
            self.assertEqual(self.embed_color(name, ""), embed_colors.DEFAULT_COLOR)


class ChzzkScriptTest(unittest.TestCase):
    def setUp(self):
        self.module = load("chzzk_watch.py", "chzzk_watch_test")

    def test_member_name(self):
        self.module.EMBED_COLOR = "hina"
        payload = self.module.build_payload(dict(LIVE))
        self.assertEqual(payload["embeds"][0]["color"], 0xD0A382)

    def test_hex_and_default(self):
        self.module.EMBED_COLOR = "#ff8ca1"
        self.assertEqual(self.module.build_payload(dict(LIVE))["embeds"][0]["color"], 0xFF8CA1)
        self.module.EMBED_COLOR = "그런사람없음"
        self.assertEqual(self.module.build_payload(dict(LIVE))["embeds"][0]["color"], embed_colors.DEFAULT_COLOR)


class SameAsPresetTest(unittest.TestCase):
    def test_scripts_and_module_agree(self):
        modules = [
            load("webhook/cafe_watch.py", "agree_webhook"),
            load("bot/cafe_watch.py", "agree_bot"),
            load("chzzk_watch.py", "agree_chzzk"),
        ]
        values = ["tabi", "타비", "yuni", "메리", "gangji", "#5EC6D8", "#abc", "", "모름", None]
        for module in modules:
            for value in values:
                self.assertEqual(
                    module.parse_color(value),
                    embed_colors.parse_color(value),
                    f"{module.__name__} {value!r}",
                )


class EnvTest(unittest.TestCase):
    """EMBED_COLOR 환경변수에도 이름을 쓸 수 있는지 (새 프로세스에서 확인)."""

    def run_script(self, script, env_color):
        code = (
            "import importlib.util as u\n"
            f"s = u.spec_from_file_location('m', {script!r})\n"
            "m = u.module_from_spec(s)\n"
            "s.loader.exec_module(m)\n"
            "print('COLOR', '%06X' % m.parse_color(m.EMBED_COLOR))\n"
        )
        env = dict(os.environ, EMBED_COLOR=env_color, SHOW_PREVIEW="false")
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return [line for line in result.stdout.splitlines() if line.startswith("COLOR")][-1]

    def test_env_preset_webhook(self):
        self.assertEqual(self.run_script("webhook/cafe_watch.py", "타비"), "COLOR A9E5FF")

    def test_env_preset_bot(self):
        self.assertEqual(self.run_script("bot/cafe_watch.py", "mary"), "COLOR EFD379")

    def test_env_preset_chzzk(self):
        self.assertEqual(self.run_script("chzzk_watch.py", "gangji"), "COLOR 8182B8")


if __name__ == "__main__":
    unittest.main()
