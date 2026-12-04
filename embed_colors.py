#!/usr/bin/env python3
"""디스코드 임베드 색 고르기

config.json 의 notify.embed_color (또는 환경변수 EMBED_COLOR)에는 두 가지를 쓸 수 있습니다.

  "embed_color": "tabi"      멤버 이름 / ID  (아래 PRESETS)
  "embed_color": "#a9e5ff"   hex 코드 (예전과 똑같이 동작)

모르는 이름이나 잘못된 hex 는 기본색(#5EC6D8)으로 보냅니다.

  python3 embed_colors.py          쓸 수 있는 이름과 색 목록
  python3 embed_colors.py tabi     그 이름이 무슨 색이 되는지 확인
"""
import re
import sys

DEFAULT_COLOR = 0x5EC6D8
DEFAULT_HEX = "#5EC6D8"

# 스텔라이브 활동 멤버 14명 + 설립자 강지. 색은 공식 프로필의 상징색을 따랐습니다.
PRESETS = [
    {"id": "yuni", "name": "아야츠노 유니", "aliases": ["유니", "Ayatsuno Yuni"], "color": "#ad97f3"},
    {"id": "huya", "name": "사키하네 후야", "aliases": ["후야", "Sakihane Huya"], "color": "#5c457f"},
    {"id": "hina", "name": "시라유키 히나", "aliases": ["히나", "Shirayuki Hina"], "color": "#d0a382"},
    {"id": "mashiro", "name": "네네코 마시로", "aliases": ["마시로", "Neneko Mashiro"], "color": "#540a0a"},
    {"id": "lize", "name": "아카네 리제", "aliases": ["리제", "Akane Lize"], "color": "#7d3635"},
    {"id": "tabi", "name": "아라하시 타비", "aliases": ["타비", "Arahashi Tabi"], "color": "#a9e5ff"},
    {"id": "shibuki", "name": "텐코 시부키", "aliases": ["시부키", "Tenko Shibuki"], "color": "#d7c6e8"},
    {"id": "rin", "name": "아오쿠모 린", "aliases": ["린", "Aokumo Rin"], "color": "#4d7dcd"},
    {"id": "nana", "name": "하나코 나나", "aliases": ["나나", "Hanako Nana"], "color": "#ff8ca1"},
    {"id": "riko", "name": "유즈하 리코", "aliases": ["리코", "Yuzuha Riko"], "color": "#8fe1b0"},
    {"id": "toa", "name": "시즈키 토아", "aliases": ["토아", "Shizuki Toa"], "color": "#9347a1"},
    {"id": "rang", "name": "코가네 랑", "aliases": ["랑", "Cogane Rang", "Kogane Rang"], "color": "#ffc14b"},
    {"id": "hiyori", "name": "하나요 히요리", "aliases": ["히요리", "Hanayo Hiyori"], "color": "#f4a5c2"},
    {"id": "mary", "name": "토키노 메리", "aliases": ["메리", "Tokino Mary"], "color": "#efd379"},
    {"id": "gangji", "name": "강지", "aliases": ["강지", "설립자", "Kang Ji"], "color": "#8182b8"},
]

DEFAULT_NAMES = ["default", "기본", "기본색"]


def _key(text):
    """이름을 비교하기 좋게 소문자로 바꾸고 띄어쓰기 · - _ . 를 지웁니다."""
    return re.sub(r"[\s._\-]", "", str(text if text is not None else "")).lower()


def _build_index():
    index = {}
    for preset in PRESETS:
        for alias in [preset["id"], preset["name"], *preset["aliases"]]:
            index[_key(alias)] = preset
    for alias in DEFAULT_NAMES:
        index[_key(alias)] = {"id": "default", "name": "기본색", "aliases": [], "color": DEFAULT_HEX}
    return index


INDEX = _build_index()


def find_preset(value):
    """이름이나 ID 로 프리셋을 찾습니다. 없으면 None."""
    return INDEX.get(_key(value))


def preset_color(value, default=None):
    """이름이나 ID 에 해당하는 색 숫자. 모르는 값이면 default."""
    preset = find_preset(value)
    if preset is None:
        return default
    return int(preset["color"].lstrip("#"), 16)


def parse_color(value, default=DEFAULT_COLOR):
    """이름/ID 또는 hex 코드를 디스코드 색 숫자(0xRRGGBB)로 바꿉니다."""
    text = str(value if value is not None else "").strip()
    preset = preset_color(text)
    if preset is not None:
        return preset
    if text.startswith("#"):
        text = text[1:]
    elif text.lower().startswith("0x"):
        text = text[2:]
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    try:
        return int(text, 16) & 0xFFFFFF
    except ValueError:
        return default


def describe(preset):
    """이름 · 색 · ID 를 한 줄로."""
    return f"{preset['color']}  {preset['name']}  ({preset['id']})"


def main(argv):
    if len(argv) > 1:
        value = " ".join(argv[1:]).strip()
        color = parse_color(value, None)
        if color is None:
            print(f"{value!r} 은(는) 모르는 이름입니다. 아래 목록에서 골라 주세요.")
            return 1
        print(f"{value} -> #{color:06X}")
        return 0
    print("config.json 의 notify.embed_color 에 넣을 수 있는 값")
    print("-" * 40)
    for preset in PRESETS:
        print(describe(preset))
    print(describe({"name": "기본색", "color": DEFAULT_HEX, "id": "default"}))
    print()
    print('"embed_color": "tabi"   또는   "embed_color": "#a9e5ff"')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
