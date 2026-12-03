# 네이버 카페 새 글 + 치지직 생방송 → 디스코드 알림

네이버 카페에서 **특정 작성자**가 새 글을 올리면, 그리고 **치지직 채널**이 방송을 켜면
디스코드 채널로 알려 주는 봇입니다. 내 컴퓨터를 켜 둘 필요 없이 **GitHub Actions**가 5분마다 확인합니다. (무료)

보내는 방법이 두 가지고, 저장소 안에서도 완전히 나눠 두었습니다. **하나만 고르면 됩니다.**

| | 1) 웹훅 방식 | 2) 봇 토큰 방식 |
| --- | --- | --- |
| 폴더 | [`webhook/`](webhook/README.md) | [`bot/`](bot/README.md) |
| 설명서 | **[webhook/README.md](webhook/README.md)** | **[bot/README.md](bot/README.md)** |
| 워크플로 | `.github/workflows/cafe-webhook.yml` | `.github/workflows/cafe-bot.yml` |
| 코드 | `webhook/cafe_watch.py` | `bot/cafe_watch.py` |
| 기록 파일 | `webhook/state.json` | `bot/state.json` |
| 등록할 Secret | `DISCORD_WEBHOOK_URL` **1개** | `DISCORD_TOKEN`, `DISCORD_CHANNEL_ID` **2개** |
| 디스코드 준비 | 채널 웹훅 URL 복사 (끝) | 봇 생성 + 서버 초대 + 채널 ID |
| 난이도 | ⭐ 아주 쉬움 (2분) | ⭐⭐ 조금 더 (5분) |
| 원문 링크 | 임베드 **제목을 클릭** | **[ 원문 보기 ↗ ] 버튼** |
| 추천 | 처음이거나 빨리 쓰고 싶을 때 | 버튼까지 깔끔하게 받고 싶을 때 |

> 둘 다 등록하면 **봇 토큰 방식만** 실행되고 웹훅 쪽은 쉽니다(알림이 두 번 오지 않습니다).
> 치지직 알림도 같은 규칙으로, 봇 토큰이 있으면 버튼이 붙는 봇으로 보냅니다.

## 공통 기능

- 네이버 카페 최신 글(기본 최신 150건)을 5분마다 확인합니다.
- 지켜보는 작성자(닉네임)의 **새 글만** 골라 디스코드로 보냅니다.
- 알림 카드에 **글 제목, 작성자, 게시판, 작성 시간, 본문 미리보기, 썸네일**이 함께 들어갑니다.
  - 본문을 공개로 읽을 수 없는 카페(회원 전용 글)는 제목·게시판·시간만 넣고 넘어갑니다.
- **멘션을 고를 수 있습니다.** `@everyone`(기본) / `@here` / 특정 역할 / 멘션 없이 조용히
- **키워드 필터**: 제목에 `공지`가 들어온 글만, 또는 `잡담`이 들어온 글만 빼고 받을 수 있습니다.
- **임베드 색**을 바꿀 수 있습니다. 멤버 상징색은 **이름만** 적으면 되고(`"embed_color": "tabi"`), 그 밖의 색은 예전처럼 hex 코드(`#5EC6D8`)로 적습니다. (기본 `#5EC6D8`)
- 이미 보낸 글은 `state.json`에 기록해 두고 **다시 보내지 않습니다.**
- 처음 켤 때는 기존 글을 **알림 없이 기록만** 하므로, 시작하자마자 지난 글이 우르르 오지 않습니다.
- 확인 페이지를 늘려도 예전 글이 새 글처럼 몰려오지 않게 처리합니다.
- 아직 설정을 안 했으면 실행 로그에 무엇을 채워야 하는지 안내만 남기고 **조용히 끝납니다**(빨간 실패로 쌓이지 않습니다).

## 바로 시작하기

- **가장 쉬운 길** → [webhook/README.md](webhook/README.md) — 웹훅 URL 하나만 등록
- **링크 버튼까지** → [bot/README.md](bot/README.md) — 디스코드 봇 토큰 등록
- **치지직 생방송 알림** → 아래 [치지직 생방송 알림](#-치지직-생방송-알림) — 채널 ID만 넣으면 끝

두 설명서 모두 저장소 복사부터 최초 실행, 외부 타이머(SteadyCron) 설정까지 혼자서 끝낼 수 있게 적어 두었습니다.

## ⚙️ 설정은 `config.json` 한 곳에서

카페·알림 설정은 저장소 맨 위의 **[`config.json`](config.json)** 에 모아 두었습니다.
파일 하나만 고치면 되고, 워크플로 파일은 건드리지 않아도 됩니다.

```json
{
  "cafe": {
    "club_id": "12345678",
    "url_name": "mycafe",
    "writers": ["홍길동", "김철수"],
    "pages": 3
  },
  "notify": {
    "mention_type": "everyone",
    "include_keywords": [],
    "exclude_keywords": [],
    "embed_color": "#5EC6D8",
    "show_preview": true,
    "preview_length": 120
  },
  "webhook": {
    "username": "카페 알림이",
    "avatar_url": ""
  },
  "chzzk": {
    "channel_ids": [],
    "mention_type": ""
  }
}
```

| 위치 | 키 | 설명 |
| --- | --- | --- |
| `cafe` | `club_id` | 카페 숫자 ID (`clubid=12345678` 의 숫자) |
| | `url_name` | 카페 영문 주소 (`https://cafe.naver.com/` 뒤) |
| | `writers` | 알림 받을 작성자 닉네임 목록 |
| | `pages` | 확인할 페이지 수 (기본 3 = 최신 150건, 최대 10) |
| `notify` | `mention_type` | `everyone` / `here` / `role:역할ID` / `none` |
| | `include_keywords` | 제목에 이 단어가 있어야 알림 (비우면 전체) |
| | `exclude_keywords` | 제목에 이 단어가 있으면 알림 안 함 |
| | `embed_color` | 임베드 색 — 멤버 이름(`tabi`) 또는 hex 코드(`#5EC6D8`) |
| | `show_preview` | 본문 미리보기를 넣을지 (`true`/`false`) |
| | `preview_length` | 미리보기 글자 수 (기본 120) |
| `webhook` | `username` | 웹훅 봇 이름 (비우면 디스코드에 등록한 이름 그대로) |
| | `avatar_url` | 웹훅 봇 프로필 사진 주소 |
| `chzzk` | `channel_ids` | 지켜볼 치지직 채널 ID 목록 |
| | `mention_type` | 치지직 알림만 다른 멘션을 쓰고 싶을 때 (비우면 `notify` 값) |

> **환경변수가 이깁니다.** 워크플로 파일(`.github/workflows/*.yml`)의 `env` 에 `CAFE_CLUB_ID`,
> `MENTION_TYPE` 처럼 같은 이름의 값을 적으면 `config.json` 보다 우선합니다. 예전 방식으로
> 워크플로에 값을 적어 두었다면 그대로 동작합니다.

### 멘션 4가지

| 값 | 결과 |
| --- | --- |
| `everyone` (기본) | `@everyone` |
| `here` | `@here` |
| `role:123456789012345678` | 그 역할 멘션 (`<@&역할ID>`) |
| `none` | 멘션 없이 조용하게 |

역할 ID는 디스코드 설정 → **고급 → 개발자 모드** 를 켠 뒤, 서버 설정 → 역할에서
**우클릭 → ID 복사** 로 확인합니다.

### 키워드 필터

- `"include_keywords": ["공지", "휴방"]` → 제목에 `공지` 또는 `휴방`이 있는 글만 알림
- `"exclude_keywords": ["잡담", "광고"]` → 그 단어가 들어간 글은 알림에서 뺌
- 둘 다 비우면(기본) 지켜보는 작성자의 모든 새 글을 알립니다.

### 임베드 색 — 멤버 상징색으로 한 줄

`notify.embed_color` 에 **멤버 이름**을 넣으면 알림 카드 왼쪽 테두리가 그 멤버의 상징색이 됩니다.
hex 코드도 예전처럼 그대로 쓸 수 있습니다. **카페 알림과 치지직 알림이 같은 값**을 씁니다.

```json
"notify": {
  "embed_color": "tabi"
}
```

| `embed_color` 값 | 멤버 | 색 |
| --- | --- | --- |
| `yuni` · `유니` | 아야츠노 유니 | `#ad97f3` |
| `huya` · `후야` | 사키하네 후야 | `#5c457f` |
| `hina` · `히나` | 시라유키 히나 | `#d0a382` |
| `mashiro` · `마시로` | 네네코 마시로 | `#540a0a` |
| `lize` · `리제` | 아카네 리제 | `#7d3635` |
| `tabi` · `타비` | 아라하시 타비 | `#a9e5ff` |
| `shibuki` · `시부키` | 텐코 시부키 | `#d7c6e8` |
| `rin` · `린` | 아오쿠모 린 | `#4d7dcd` |
| `nana` · `나나` | 하나코 나나 | `#ff8ca1` |
| `riko` · `리코` | 유즈하 리코 | `#8fe1b0` |
| `toa` · `토아` | 시즈키 토아 | `#9347a1` |
| `rang` · `랑` | 코가네 랑 | `#ffc14b` |
| `hiyori` · `히요리` | 하나요 히요리 | `#f4a5c2` |
| `mary` · `메리` | 토키노 메리 | `#efd379` |
| `gangji` · `강지` | 강지 (설립자) | `#8182b8` |
| `default` · `기본` · `기본색` | 기본색 | `#5EC6D8` |

- `tabi` · `타비` · `아라하시 타비` · `Arahashi Tabi` 는 모두 같은 색입니다. 띄어쓰기·대소문자는 상관없습니다.
- 모르는 이름이나 잘못된 hex 코드를 적으면 **기본색(`#5EC6D8`)으로 보내고 알림은 그대로 옵니다.**
- 워크플로의 `EMBED_COLOR` 환경변수에도 같은 이름을 쓸 수 있습니다.
- 다른 색을 쓰고 싶으면 hex 코드를 그대로 적으면 됩니다. (`"embed_color": "#ffd400"`)

## 🔴 치지직 생방송 알림

지켜보는 치지직 채널이 **방송을 켜면 한 번만** 디스코드로 알려 줍니다.
같은 방송이 계속 켜져 있는 동안에는 다시 보내지 않고, 방송이 끝난 뒤 새로 켜면 또 알립니다.

1. **채널 ID 확인**: 치지직에서 채널에 들어가면 주소가 `https://chzzk.naver.com/abcdef0123456789...` 처럼
   나옵니다. `/` 뒤의 긴 영문·숫자가 채널 ID입니다.
2. **`config.json` 의 `chzzk.channel_ids` 에 넣기** (여러 명이면 목록에 이어서 추가)

   ```json
   "chzzk": {
     "channel_ids": ["abcdef0123456789abcdef0123456789"],
     "mention_type": ""
   }
   ```

3. **디스코드 Secret은 위에서 고른 방식 그대로** 쓰면 됩니다.
   웹훅만 등록했다면 웹훅으로, 봇 토큰까지 등록했다면 **[ 방송 보러가기 ↗ ] 버튼이 붙은 봇**으로 보냅니다.
4. **Actions 탭 → 왼쪽 `chzzk` → Run workflow** 로 한 번 실행해 보세요.
   `테스트 메시지만 보내기` 를 체크하면 지금 방송 정보(또는 가장 최근 방송)로 `[테스트]` 알림을 보냅니다.

알림 카드에는 **방송 제목, 채널 이름·프로필 사진, 카테고리, 시청자 수, 방송 시작 시각, 썸네일**이 들어갑니다.
`chzzk.channel_ids` 가 비어 있으면 아무 것도 하지 않고 조용히 끝납니다.

> 방송 상태는 `chzzk_state.json` 에 기록해 두고 중복 알림을 막습니다. 이 파일은 봇이 자동으로 커밋합니다.

## 파일 구조

```
config.json          # 카페·알림·치지직 설정 (여기만 고치면 됩니다)
embed_colors.py      # 임베드 색 프리셋 (멤버 이름 -> 상징색)
webhook/
  cafe_watch.py      # 웹훅 전용 코드 (DISCORD_WEBHOOK_URL)
  state.json         # 이미 본 글 목록 (봇이 자동으로 갱신·커밋)
  README.md          # 웹훅 방식 설명서
bot/
  cafe_watch.py      # 봇 토큰 전용 코드 (DISCORD_TOKEN + DISCORD_CHANNEL_ID, [ 원문 보기 ↗ ] 버튼)
  state.json         # 이미 본 글 목록
  README.md          # 봇 토큰 방식 설명서
chzzk_watch.py       # 치지직 생방송 알림 코드
chzzk_state.json     # 이미 알린 방송 기록
tests/               # 단위 테스트 (python3 -m unittest discover -s tests)
.github/workflows/
  cafe-webhook.yml   # 웹훅 방식 5분 스케줄
  cafe-bot.yml       # 봇 토큰 방식 5분 스케줄
  chzzk.yml          # 치지직 생방송 5분 스케줄
```

## 참고

- 네이버 카페의 공개 글 목록 API와 공개 글 본문 API를 읽기 전용으로 사용합니다. 로그인·글쓰기·댓글은 하지 않습니다.
- 치지직 공개 API로 방송 상태만 확인합니다.
- 누구나 볼 수 있는 **공개 카페**에서만 동작합니다. (로그인이 필요한 카페는 읽을 수 없습니다)
- 카페나 치지직 쪽에서 응답을 막거나 형식이 바뀌면 동작하지 않을 수 있습니다.

## 📄 라이선스

이 저장소의 **코드는 커스텀 라이선스**를 따릅니다. — `Panda-LrOr7l Custom Source License (Non-Publication, Attribution Required)` · `Copyright (c) 2026 panda-lror7l`
전문은 [LICENSE](LICENSE)에 있으며, 요약하면 다음과 같습니다.

- **허용** — 비상업적·개인적 목적에 한해 **사용 · 복사 · 수정 · 병합**
- **금지** — 원작자의 사전 서면 허가 없는 **출판**(인쇄물·전자책·상업용 패키지·유료 서비스 등)과 상업적·영리적 판매·제공
- **배포 시** — 비상업적 공유라도 원작자(`panda-lror7l`) 표시, 원본 저장소 출처, 라이선스 전문을 그대로 함께 표시
- **위반 시** — 부여된 권리가 즉시 자동 종료
