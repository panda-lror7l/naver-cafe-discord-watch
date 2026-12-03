# 웹훅 방식 — 가장 쉬운 방법

디스코드 **채널 웹훅 URL 하나만** 등록하면 끝입니다.
디스코드 봇을 만들지도, 서버 권한을 건드리지도 않습니다. (약 2분)

- 코드: `webhook/cafe_watch.py`
- 워크플로: `.github/workflows/cafe-webhook.yml`
- 등록할 Secret: `DISCORD_WEBHOOK_URL` (**1개**)
- 설정 파일: 저장소 맨 위의 **`config.json`** (카페·알림 설정은 전부 여기서)
- 원문 이동: 임베드 **제목을 클릭** (웹훅은 링크 버튼을 지원하지 않습니다)

> 링크 버튼까지 원한다면 [봇 토큰 방식](../bot/README.md)을 쓰세요.

---

## 준비물

- GitHub 계정 (무료)
- 디스코드 서버와, 알림을 받을 채널
- 끝입니다. 봇은 필요 없습니다.

## 1. 저장소 복사하기

이 저장소 오른쪽 위의 **Use this template → Create a new repository** 를 누르거나,
**Fork** 를 눌러 내 계정으로 복사합니다.

> 복사한 저장소는 **Public**이어도 됩니다. (웹훅 URL은 저장소에 저장하지 않고 Secrets에 넣습니다)

## 2. 디스코드 웹훅 URL 만들기

1. 디스코드에서 알림 받을 채널을 **우클릭 → 채널 편집** (또는 톱니바퀴 아이콘)
2. 왼쪽 **연동(Integrations)** → **웹후크(Webhooks)** → **새 웹후크(New Webhook)**
3. 이름과 사진을 원하는 대로 바꿉니다. (알림이 올 때 보이는 이름입니다)
   - 나중에 `config.json` 의 `"webhook"` 값으로도 바꿀 수 있습니다.
4. **웹훅 URL 복사(Copy Webhook URL)** 를 누릅니다.
   - `https://discord.com/api/webhooks/1234.../abcd...` 처럼 생겼습니다.
   - 이 URL을 아는 사람은 채널에 글을 보낼 수 있으니 공개하지 마세요.

## 3. GitHub Secrets 등록

복사한 저장소에서 **Settings → Secrets and variables → Actions → New repository secret**
을 눌러 하나만 추가합니다.

| Name | Value |
| --- | --- |
| `DISCORD_WEBHOOK_URL` | 2단계에서 복사한 웹훅 URL |

## 4. 어떤 카페의 누구를 지켜볼지 정하기

저장소 맨 위의 **`config.json`** 을 열어(연필 아이콘 → 수정) `cafe` 부분만 채웁니다.

```json
"cafe": {
  "club_id": "12345678",
  "url_name": "mycafe",
  "writers": ["홍길동"],
  "pages": 3
}
```

예를 들어 카페 주소가 `https://cafe.naver.com/mycafe` 이고 `홍길동`님의 글만 받는다면
`club_id` 에 카페 숫자 ID, `url_name` 에 `mycafe`, `writers` 에 `"홍길동"` 을 넣으면 됩니다.

- **club_id**: 카페 글 주소의 `clubid=12345678` 에서 확인
- **url_name**: `https://cafe.naver.com/` 뒤에 오는 영문 주소
- **writers**: 작성자 **닉네임** (여러 명이면 `["홍길동", "김철수"]`)
- **pages** (선택): 확인할 페이지 수. 기본 `3` = 최신 150건, 최대 `10`

### 카페 숫자 ID(club_id) 찾는 법

1. 카페의 게시글 하나를 엽니다.
2. 주소창에 `clubid=12345678` 처럼 숫자가 보입니다. **그 숫자가 카페 ID** 입니다.
3. (또는) 카페 페이지에서 `F12` → **Network** 탭 → `clubid` 검색

> ⚠️ 로그인해야 볼 수 있는 **비공개·멤버 전용 카페**는 읽을 수 없습니다. **공개 카페**에서만 동작합니다.

## 5. 처음 한 번 수동으로 실행하기

1. 저장소의 **Actions** 탭 → 왼쪽에서 **cafe-webhook** 선택
2. **Run workflow** → `테스트 메시지만 보내기` 는 그대로 두고 **Run workflow**
3. 초록 체크가 뜨면 성공입니다. 이 첫 실행은 **기존 글을 기록만 하고 알림은 보내지 않습니다.**
4. **테스트 메시지를 받아 보고 싶다면** `테스트 메시지만 보내기` 를 **체크**하고 실행하세요.
   지난 글 하나를 `[테스트]` 표시로 보내고, 못 찾으면 연결 확인용 메시지를 보냅니다.

이후로는 5분마다 자동으로 확인합니다.

## 6. 알림 카드 꾸미기 (선택, 1분)

같은 `config.json` 의 `notify` 부분만 고치면 됩니다.

```json
"notify": {
  "mention_type": "everyone",
  "include_keywords": [],
  "exclude_keywords": [],
  "embed_color": "#5EC6D8",
  "show_preview": true,
  "preview_length": 120
}
```

| 값 | 설명 | 예 |
| --- | --- | --- |
| `mention_type` | `@everyone` 대신 다른 멘션 | `everyone` / `here` / `role:역할ID` / `none` |
| `include_keywords` | 제목에 이 단어가 있어야 알림 | `["공지", "휴방"]` |
| `exclude_keywords` | 제목에 이 단어가 있으면 알림 안 함 | `["잡담", "광고"]` |
| `embed_color` | 임베드 왼쪽 색 — 멤버 이름 또는 hex | `"tabi"` · `"#5EC6D8"` |
| `show_preview` | 본문 미리보기 넣기 | `true` / `false` |
| `preview_length` | 미리보기 글자 수 | `120` |

- **멘션 끄기**: `"mention_type": "none"` — 알림은 오지만 아무도 울리지 않습니다.
- **멤버 색으로 한 줄**: `"embed_color": "tabi"` 처럼 멤버 이름을 넣으면 그 멤버 상징색으로 옵니다.
  (`tabi` · `타비` · `아라하시 타비` · `#a9e5ff` 모두 같은 색 — 전체 표는 [저장소 README](../README.md))
- **역할 멘션**: 디스코드 개발자 모드를 켜고 서버 설정 → 역할 → **우클릭 → ID 복사** 후
  `"mention_type": "role:123456789012345678"`
- **웹훅 이름·프사 바꾸기** (선택):

  ```json
  "webhook": {
    "username": "카페 알림이",
    "avatar_url": "https://.../프사.png"
  }
  ```

  비워 두면 디스코드에 등록한 웹훅 이름·사진이 그대로 쓰입니다.

> 워크플로(`cafe-webhook.yml`)의 `env` 에 `MENTION_TYPE`, `INCLUDE_KEYWORDS` 처럼 같은 이름의 값을
> 적으면 `config.json` 보다 우선합니다. 예전에 워크플로에 값을 적어 두었다면 그대로 동작합니다.

## 7. 더 촘촘하게 (선택): 외부 타이머로 실행시키기

GitHub 무료 스케줄은 붐빌 때 몇 분~수십 분 늦을 수 있습니다.
그게 싫다면 무료 크론 서비스로 `workflow_dispatch`를 대신 호출할 수 있습니다.
(예: SteadyCron, cron-job.org — 각 서비스의 무료 정책은 바뀔 수 있으니 약관을 확인하세요.)

1. GitHub → **Settings → Developer settings → Personal access tokens** 에서
   `repo`(또는 이 저장소의 `Actions: write`) 권한 토큰을 만듭니다.
2. 크론 서비스에서 아래 요청을 5분마다 보내도록 등록합니다.

```bash
curl -X POST \
  -H "Authorization: Bearer <토큰>" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/<내계정>/<저장소>/actions/workflows/cafe-webhook.yml/dispatches \
  -d '{"ref":"main"}'
```

> 이 토큰은 저장소를 수정할 수 있는 강한 권한입니다. 크론 서비스 계정에서만 쓰고 새지 않게 관리하세요.
> `cafe-webhook.yml`의 `schedule:` 은 지워도 되고, 그대로 두면 GitHub 스케줄과 외부 타이머가 함께 실행됩니다
> (동시 실행은 `concurrency` 설정으로 막혀 있어 글이 두 번 오지 않습니다).

---

## 설정값 정리

| 설정 (config.json) | 환경변수 (덮어쓰기) | 필수 | 설명 |
| --- | --- | --- | --- |
| Secret | `DISCORD_WEBHOOK_URL` | ✅ | 디스코드 채널 웹훅 URL |
| `cafe.club_id` | `CAFE_CLUB_ID` | ✅ | 카페 숫자 ID |
| `cafe.url_name` | `CAFE_URL_NAME` | ✅ | 카페 영문 주소 |
| `cafe.writers` | `CAFE_WRITERS` | ✅ | 알림 받을 작성자 닉네임 (쉼표 구분) |
| `cafe.pages` | `CAFE_PAGES` | | 확인할 페이지 수 (기본 3) |
| `notify.mention_type` | `MENTION_TYPE` | | everyone(기본) / here / role:역할ID / none |
| `notify.include_keywords` | `INCLUDE_KEYWORDS` | | 제목 포함 키워드 (쉼표 구분) |
| `notify.exclude_keywords` | `EXCLUDE_KEYWORDS` | | 제목 제외 키워드 (쉼표 구분) |
| `notify.embed_color` | `EMBED_COLOR` | | 임베드 색 — 멤버 이름(`tabi`) 또는 hex (기본 `#5EC6D8`) |
| `notify.show_preview` | `SHOW_PREVIEW` | | 본문 미리보기 사용 (기본 true) |
| `notify.preview_length` | `PREVIEW_LENGTH` | | 미리보기 글자 수 (기본 120) |
| `webhook.username` | `WEBHOOK_USERNAME` | | 웹훅 봇 이름 |
| `webhook.avatar_url` | `WEBHOOK_AVATAR_URL` | | 웹훅 봇 프로필 사진 주소 |

## 문제 해결

### 알림이 안 와요

- **Actions** 탭에서 **cafe-webhook** 실행 기록이 초록 체크인지 확인하세요.
- 실행됐는데 `안내` 단계만 있고 끝났다면 → `DISCORD_WEBHOOK_URL` Secret이 비어 있거나,
  `DISCORD_TOKEN` + `DISCORD_CHANNEL_ID` 가 함께 등록되어 웹훅이 쉬고 있는 경우입니다. 로그에 어느 쪽인지 나옵니다.
- 로그에 `알림 대상 0건` 이면 그 사이 새 글이 없었던 것입니다.
- 로그에 `키워드 조건에 맞지 않아 알림 생략` 이 보이면 `include_keywords` / `exclude_keywords` 때문입니다.
- 작성자 닉네임이 실제 카페 닉네임과 **정확히 같아야** 합니다(띄어쓰기 포함).
- 임베드 제목을 누르면 원문으로 갑니다. (웹훅은 링크 버튼을 지원하지 않습니다)

### 카드에 본문 미리보기가 없어요

- 회원만 볼 수 있는 글은 본문을 읽을 수 없어 제목·게시판·시간만 표시됩니다.
- `"show_preview": false` 로 꺼 두었는지 확인하세요.

### 멘션이 안 울려요

- `mention_type` 이 `none` 인지 확인하세요.
- 역할 멘션은 **역할 ID 숫자**가 맞아야 합니다. 서버 설정 → 역할 → ID 복사로 다시 확인하세요.
- 웹훅이 그 채널에서 `@everyone` 을 멘션할 권한이 있는지 확인하세요.

### 설정 전인데 워크플로가 계속 돌아요

- 정상입니다. `config.json` 의 `cafe` 값이 비어 있거나 예시 그대로면 로그에 "설정이 아직 끝나지 않았습니다" 안내만 남기고 끝납니다.

### `HTTP 401 / 404` (전송 실패)

- 웹훅 URL이 잘렸거나 이미 삭제된 웹훅입니다. 2단계를 다시 해서 URL을 새로 등록하세요.

### 5분마다가 아니라 10~20분마다 와요

- GitHub Actions 무료 스케줄의 지연입니다. 위 7번(외부 타이머)을 참고하세요.

### 저장소를 오래 안 건드리면 멈춰요

- GitHub은 60일 동안 저장소 활동이 없으면 예약 실행을 끕니다. 이 봇은 `webhook/state.json`을
  주기적으로 커밋하고, 글 기록이 없을 때도 7일에 한 번 `heartbeat`를 남겨 스케줄이 꺼지지 않게 합니다.
