#!/usr/bin/env python3
"""치지직 생방송 시작 -> 디스코드 알림 (GitHub Actions용)

방송이 켜진 순간에 한 번만 알립니다. 같은 방송이 계속 켜져 있으면 다시 보내지 않습니다.

설정은 저장소 맨 위의 config.json 의 "chzzk" 부분에서 하고, 환경변수에 값을 적으면
그 값이 config.json 보다 우선합니다.

  DISCORD_WEBHOOK_URL : 있으면 웹훅으로 보냅니다
  DISCORD_TOKEN       : DISCORD_CHANNEL_ID 와 함께 있으면 봇으로 보냅니다 ([ 방송 보러가기 ↗ ] 버튼)
  DISCORD_CHANNEL_ID  : 알림을 보낼 채널 ID
  CHZZK_CHANNEL_IDS   : 지켜볼 치지직 채널 ID (쉼표로 여러 명, 비우면 아무 것도 하지 않음)
  MENTION_TYPE        : everyone(기본) / here / role:역할ID / none
  EMBED_COLOR         : 임베드 색 (예: #5EC6D8 또는 멤버 이름 tabi)

동작
- 채널마다 방송 상태를 확인하고, 새 방송이 시작되면 방송 제목·카테고리·시청자 수·썸네일·
  채널 프로필 사진을 담아 알립니다.
- 이미 알린 방송은 chzzk_state.json 에 기록해 두고 다시 보내지 않습니다.
- CHZZK_CHANNEL_IDS 가 비어 있으면 실패가 아니라 안내만 남기고 조용히 끝납니다.
- python3 chzzk_watch.py --test : 지금(또는 가장 최근) 방송 정보로 [테스트] 알림을 보냅니다.
  (chzzk_state.json 은 건드리지 않습니다)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
try:
    import embed_colors  # 저장소 맨 위의 색 프리셋 (없으면 hex 코드만 읽습니다)
except ImportError:
    embed_colors = None


def read_config():
    """config.json 을 찾아 읽습니다. 없으면 빈 설정으로 시작합니다."""
    paths = []
    custom = os.getenv("CONFIG_FILE", "").strip()
    if custom:
        paths.append(custom if os.path.isabs(custom) else os.path.join(HERE, custom))
    paths.append(os.path.join(HERE, "config.json"))
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            continue
        except Exception as e:
            print(f"config.json 을 읽지 못했습니다 ({path}): {e}")
            continue
        if isinstance(data, dict):
            print(f"설정 파일: {path}")
            return data
    return {}


CONFIG = read_config()


def cfg(path, default=None):
    """config.json 안의 값을 점(.)으로 구분한 경로로 꺼냅니다."""
    node = CONFIG
    for key in path.split("."):
        if not isinstance(node, dict) or key not in node:
            return default
        node = node[key]
    return default if node is None else node


def setting(env_name, cfg_path, default=""):
    """환경변수가 있으면 그 값, 없으면 config.json 값, 둘 다 없으면 기본값."""
    raw = os.getenv(env_name)
    if raw is not None and raw.strip():
        return raw.strip()
    value = cfg(cfg_path)
    if isinstance(value, (list, tuple)):
        return ",".join(str(v).strip() for v in value if str(v).strip())
    if isinstance(value, bool):
        return "true" if value else "false"
    return default if value is None else str(value).strip()


def split_list(text):
    return [x.strip() for x in (text or "").split(",") if x.strip()]


def to_int(x):
    try:
        return int(x)
    except Exception:
        return 0


CHANNEL_IDS = split_list(setting("CHZZK_CHANNEL_IDS", "chzzk.channel_ids"))
TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
DISCORD_CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID", "").strip()
WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
MENTION_TYPE = setting("CHZZK_MENTION_TYPE", "chzzk.mention_type", "") or setting("MENTION_TYPE", "notify.mention_type", "everyone")
EMBED_COLOR = setting("EMBED_COLOR", "notify.embed_color", "#5EC6D8")
WEBHOOK_USERNAME = setting("WEBHOOK_USERNAME", "webhook.username")
WEBHOOK_AVATAR_URL = setting("WEBHOOK_AVATAR_URL", "webhook.avatar_url")

API = "https://api.chzzk.naver.com"
DISCORD_API = "https://discord.com/api/v10"
DISCORD_UA = "DiscordBot (https://github.com/panda-lror7l/naver-cafe-discord-watch, 1.1)"
STATE_PATH = os.path.join(HERE, "chzzk_state.json")
UA = "Mozilla/5.0"
KST = timezone(timedelta(hours=9))
DEFAULT_COLOR = 0x5EC6D8
HEARTBEAT_DAYS = 7
LIVE_URL = "https://chzzk.naver.com/live/{cid}"


def send_ready():
    return bool(TOKEN and DISCORD_CHANNEL_ID) or bool(WEBHOOK_URL)


def load_state():
    st = {}
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, encoding="utf-8") as f:
                st = json.load(f)
        except Exception:
            st = {}
    st.setdefault("channels", {})
    st.setdefault("heartbeat", "")
    return st


def save_state(st):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=2)
        f.write("\n")


def http(url, headers=None, retries=2):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json", **(headers or {})})
    last = None
    for _ in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 429:
                time.sleep(min(float(e.headers.get("Retry-After", "2")), 10))
            elif 400 <= e.code < 500:
                raise
        except Exception as e:
            last = e
        time.sleep(2)
    raise last


def get_json(path):
    data = json.loads(http(f"{API}{path}", headers={"Accept-Language": "ko-KR,ko;q=0.9"}))
    if data.get("code") != 200:
        raise RuntimeError(f"치지직 응답 이상: code={data.get('code')} message={data.get('message')}")
    return data.get("content") or {}


def fetch_live_status(cid):
    return get_json(f"/polling/v2/channels/{cid}/live-status")


def fetch_channel(cid):
    return get_json(f"/service/v1/channels/{cid}")


def fetch_live_detail(cid):
    """최신 버전(v3)으로 방송 정보를 읽고, 안 되면 v2 로 한 번 더 시도합니다."""
    try:
        return get_json(f"/service/v3/channels/{cid}/live-detail")
    except Exception as e:
        print(f"live-detail v3 조회 실패, v2 로 다시 시도합니다: {e}")
        return get_json(f"/service/v2/channels/{cid}/live-detail")


def template_url(tpl):
    """"{type}" 자리를 720(없으면 480)으로 바꿔 실제 이미지 URL 을 만듭니다."""
    if not tpl:
        return None
    return tpl.replace("{type}", "720") if "{type}" in tpl else tpl


def image_ok(url):
    """Discord 가 그릴 수 있는 이미지인지 가볍게 확인합니다."""
    if not url or not url.startswith("http"):
        return False
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Range": "bytes=0-1023"})
        with urllib.request.urlopen(req, timeout=15) as r:
            ctype = (r.headers.get("Content-Type") or "").lower()
            r.read(1024)
            return r.status == 200 and ctype.startswith("image/")
    except Exception:
        return False


def live_thumb_url(detail):
    """라이브 썸네일 후보를 차례로 살펴보고 실제로 열리는 것 하나를 돌려줍니다."""
    if not detail:
        return None
    candidates = [template_url(detail.get("liveImageUrl")), template_url(detail.get("defaultThumbnailImageUrl"))]
    try:
        thumb = (json.loads(detail.get("livePlaybackJson") or "{}").get("thumbnail") or {})
        candidates.append(template_url(thumb.get("snapshotThumbnailTemplate")))
    except Exception:
        pass
    seen = set()
    for url in candidates:
        if url and url not in seen:
            seen.add(url)
            if image_ok(url):
                return url
    return None


def clip(text, limit):
    text = text or ""
    return text if len(text) <= limit else text[: limit - 1] + "…"


def mention_parts(mention_type=None):
    """@everyone / @here / 역할 멘션 / 없음 을 (본문, allowed_mentions)로 만듭니다."""
    kind = (mention_type or MENTION_TYPE or "everyone").strip().lower()
    if kind in ("none", "off", "없음"):
        return "", {"parse": []}
    if kind == "here":
        return "@here", {"parse": ["everyone"]}
    if kind.startswith("role:"):
        role_id = kind.split(":", 1)[1].strip().lstrip("<@&").rstrip(">")
        if role_id.isdigit():
            return f"<@&{role_id}>", {"parse": [], "roles": [role_id]}
        print(f"MENTION_TYPE 의 역할 ID 가 숫자가 아니라 @everyone 으로 보냅니다: {mention_type!r}")
        return "@everyone", {"parse": ["everyone"]}
    return "@everyone", {"parse": ["everyone"]}


def parse_color(value, default=DEFAULT_COLOR):
    """색 이름(예: tabi) 또는 hex 코드를 디스코드 색 숫자로 바꿉니다."""
    if embed_colors is None:
        text = str(value if value is not None else "").strip()
        text = text[1:] if text.startswith("#") else text
        text = text[2:] if text.lower().startswith("0x") else text
        text = "".join(c * 2 for c in text) if len(text) == 3 else text
        try:
            return int(text, 16) & 0xFFFFFF
        except ValueError:
            return default
    return embed_colors.parse_color(value, default)


def send_bot(payload):
    url = f"{DISCORD_API}/channels/{DISCORD_CHANNEL_ID}/messages"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bot {TOKEN}",
        "User-Agent": DISCORD_UA,
    }
    return post(url, data, headers)


def send_webhook(payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json", "User-Agent": DISCORD_UA}
    return post(WEBHOOK_URL, data, headers)


def post(url, data, headers):
    last = None
    for _ in range(3):
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            last = f"HTTP {e.code} {detail}"
            if e.code == 429:
                try:
                    wait = float(json.loads(detail).get("retry_after", 2))
                except Exception:
                    wait = 2
                time.sleep(min(wait, 10))
                continue
            if 400 <= e.code < 500:
                raise RuntimeError(last)
            time.sleep(2)
        except Exception as e:
            last = str(e)
            time.sleep(2)
    raise RuntimeError(f"전송 실패: {last}")


def send(payload):
    """봇 토큰과 채널이 있으면 버튼이 붙는 봇으로, 아니면 웹훅으로 보냅니다."""
    if TOKEN and DISCORD_CHANNEL_ID:
        return send_bot(payload)
    if WEBHOOK_URL:
        return send_webhook(payload)
    raise RuntimeError("디스코드 전송 설정이 없습니다 (DISCORD_TOKEN + DISCORD_CHANNEL_ID 또는 DISCORD_WEBHOOK_URL)")


def open_time(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").replace(tzinfo=KST)
    except (TypeError, ValueError):
        return None


def build_payload(live, test=False):
    cid = live["channel_id"]
    url = LIVE_URL.format(cid=cid)
    content, allowed = mention_parts()
    embed = {
        "title": clip(f"🔴 {live['title']}", 256),
        "url": url,
        "color": parse_color(EMBED_COLOR),
        "author": {"name": clip(f"{live['channel_name']} · 치지직 생방송", 256)},
        "footer": {"text": "CHZZK 생방송 알림"},
    }
    if test:
        embed["title"] = clip(f"[테스트] {embed['title']}", 256)
    if live.get("channel_image"):
        embed["author"]["icon_url"] = live["channel_image"]
        embed["thumbnail"] = {"url": live["channel_image"]}
    fields = []
    if live.get("category"):
        fields.append({"name": "카테고리", "value": live["category"][:100], "inline": True})
    if live.get("viewers"):
        fields.append({"name": "시청자", "value": f"{to_int(live['viewers']):,}명", "inline": True})
    started = open_time(live.get("open_date"))
    if started:
        fields.append({"name": "방송 시작", "value": started.strftime("%Y-%m-%d %H:%M"), "inline": True})
        embed["timestamp"] = started.isoformat()
    if fields:
        embed["fields"] = fields
    if live.get("thumb"):
        embed["image"] = {"url": live["thumb"]}

    payload = {"embeds": [embed], "allowed_mentions": allowed}
    if content:
        payload["content"] = content
    if TOKEN and DISCORD_CHANNEL_ID:
        payload["components"] = [
            {
                "type": 1,
                "components": [
                    {"type": 2, "style": 5, "label": "방송 보러가기 ↗", "url": url},
                ],
            }
        ]
    else:
        if WEBHOOK_USERNAME:
            payload["username"] = WEBHOOK_USERNAME
        if WEBHOOK_AVATAR_URL:
            payload["avatar_url"] = WEBHOOK_AVATAR_URL
    return payload


def collect_live(cid, status):
    """방송 하나의 정보를 모읍니다. 일부 조회가 실패해도 알림은 보냅니다."""
    detail = {}
    try:
        detail = fetch_live_detail(cid)
    except Exception as e:
        print(f"[{cid}] live-detail 조회 실패: {e}")
    channel = {}
    try:
        channel = fetch_channel(cid)
    except Exception as e:
        print(f"[{cid}] 채널 정보 조회 실패: {e}")
    return {
        "channel_id": cid,
        "live_id": detail.get("liveId") or "",
        "title": detail.get("liveTitle") or status.get("liveTitle") or "생방송",
        "category": detail.get("liveCategoryValue") or status.get("liveCategoryValue") or "",
        "viewers": detail.get("concurrentUserCount") or status.get("concurrentUserCount") or 0,
        "open_date": detail.get("openDate") or status.get("openDate") or "",
        "channel_name": channel.get("channelName") or cid,
        "channel_image": channel.get("channelImageUrl") or "",
        "thumb": live_thumb_url(detail),
    }


def describe(live):
    return (f"{live['channel_name']} | {live['title']!r} | 카테고리={live.get('category') or '-'} "
            f"시청자={to_int(live.get('viewers'))} 시작={live.get('open_date') or '-'} "
            f"썸네일={'있음' if live.get('thumb') else '없음'}")


def check_channel(cid, st):
    """채널 하나를 확인합니다. 상태가 바뀌었으면 True."""
    status = fetch_live_status(cid)
    is_live = status.get("status") == "OPEN"
    open_date = status.get("openDate") or ""
    saved = st["channels"].get(cid) or {}

    if not is_live:
        if saved.get("live"):
            saved["live"] = False
            st["channels"][cid] = saved
            print(f"[{cid}] 방송이 끝났습니다")
            return True
        print(f"[{cid}] 방송 중이 아닙니다")
        return False

    if saved.get("live") and saved.get("open_date") == open_date:
        print(f"[{cid}] 이미 알린 방송이라 알림을 보내지 않습니다")
        return False

    live = collect_live(cid, status)
    code, _ = send(build_payload(live))
    print(f"[{cid}] 생방송 알림 전송 (HTTP {code}): {describe(live)}")
    st["channels"][cid] = {
        "live": True,
        "live_id": live.get("live_id", ""),
        "open_date": open_date,
        "notified_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S"),
    }
    return True


def run_test():
    if not CHANNEL_IDS:
        print("CHZZK_CHANNEL_IDS 가 비어 있어 테스트할 채널이 없습니다. (config.json 의 chzzk.channel_ids)")
        return 0
    if not send_ready():
        print("디스코드 전송 설정이 없어 테스트 메시지를 보내지 않습니다.")
        print("DISCORD_WEBHOOK_URL 또는 DISCORD_TOKEN + DISCORD_CHANNEL_ID 를 등록해 주세요.")
        return 0
    for cid in CHANNEL_IDS:
        try:
            status = fetch_live_status(cid)
            live = collect_live(cid, status)
        except Exception as e:
            print(f"[{cid}] 테스트 실패: {type(e).__name__} {e}")
            continue
        code, _ = send(build_payload(live, test=True))
        print(f"[{cid}] 테스트 알림 전송 완료 (HTTP {code}): {describe(live)}")
    return 0


def run_watch():
    if not CHANNEL_IDS:
        print("CHZZK_CHANNEL_IDS 가 비어 있어 치지직 알림을 확인하지 않습니다. (config.json 의 chzzk.channel_ids)")
        return 0
    if not send_ready():
        print("디스코드 전송 설정이 없어 치지직 알림을 보내지 않습니다.")
        print("DISCORD_WEBHOOK_URL 또는 DISCORD_TOKEN + DISCORD_CHANNEL_ID 를 등록해 주세요.")
        return 0

    st = load_state()
    changed = False
    failed = 0
    for cid in CHANNEL_IDS:
        try:
            changed = check_channel(cid, st) or changed
        except Exception as e:
            failed += 1
            print(f"[{cid}] 확인 실패: {type(e).__name__} {e}")

    today = date.today()
    try:
        last = date.fromisoformat(st["heartbeat"])
    except Exception:
        last = None
    if last is None or today - last >= timedelta(days=HEARTBEAT_DAYS):
        st["heartbeat"] = today.isoformat()
        changed = True

    if changed:
        save_state(st)
    return 1 if failed == len(CHANNEL_IDS) else 0


def main():
    try:
        if "--test" in sys.argv:
            return run_test()
        return run_watch()
    except Exception as e:
        print("실패:", type(e).__name__, e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
