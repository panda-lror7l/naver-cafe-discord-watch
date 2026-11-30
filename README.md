# 네이버 카페 새 글 → 디스코드 알림

네이버 카페에서 **특정 작성자**가 새 글을 올리면, 디스코드 채널로 바로 알려 주는 봇입니다.
내 컴퓨터를 켜 둘 필요 없이 **GitHub Actions**에서 5분마다 확인합니다. (무료)

<!-- 사용 예시 이미지 자리 -->
<!-- ![알림 예시](docs/example.png) -->

## 무엇을 해 주나요?

- 네이버 카페 최신 글(기본 최신 150건)을 5분마다 확인합니다.
- 지켜보는 작성자(닉네임)의 **새 글만** 골라 디스코드로 보냅니다.
  - `@everyone` 멘션 + 제목과 썸네일이 담긴 임베드 + **원문 보기** 링크 버튼
- 이미 보낸 글은 `state.json`에 기록해 두고 **다시 보내지 않습니다.**
- 처음 켤 때는 기존 글을 **알림 없이 기록만** 하므로, 시작하자마자 지난 글이 우르르 오지 않습니다.
- 확인 페이지를 늘려도 예전 글이 새 글처럼 몰려오지 않게 처리합니다.

## 준비물

- GitHub 계정 (무료)
- 디스코드 서버와, 알림을 받을 채널
- 디스코드 봇 (만드는 법은 아래에 있습니다)

---

## 1. 저장소 복사하기

이 저장소 오른쪽 위의 **Use this template → Create a new repository** 를 누르거나,
**Fork** 를 눌러 내 계정으로 복사합니다.

> 복사한 저장소는 **Public**이어도 됩니다. (토큰은 저장소에 저장하지 않고 Secrets에 넣습니다)

## 2. 디스코드 봇 만들기

1. <https://discord.com/developers/applications> 에 접속해 **New Application** → 이름을 정합니다.
2. 왼쪽 메뉴 **Bot** → **Reset Token** → 토큰을 복사합니다.
   - 이 토큰은 **비밀번호와 같습니다.** 채팅, 코드, 스크린샷에 절대 올리지 마세요.
   - 나중에 다시 볼 수 없으니 잃어버리면 Reset Token으로 새로 발급하면 됩니다.
3. 같은 Bot 화면에서 **Message Content Intent**는 켜지 않아도 됩니다. (글 제목은 네이버에서 받아 옵니다)
4. 왼쪽 메뉴 **OAuth2 → URL Generator** 에서
   - Scopes: `bot`
   - Bot Permissions: `View Channels`, `Send Messages`, `Embed Links`, `Mention @everyone, @here, and All Roles`
   
   를 체크하고, 만들어 진 URL로 봇을 내 서버에 초대합니다.

   > 바로 초대하려면 아래 주소에서 `내_앱_ID`만 바꿔 열어도 됩니다.
   > `https://discord.com/api/oauth2/authorize?client_id=내_앱_ID&permissions=150528&scope=bot`

5. **채널 ID** 확인: 디스코드 설정 → **고급 → 개발자 모드** 켜기 → 알림 받을 채널을 **우클릭 → 채널 ID 복사**.

## 3. GitHub Secrets 등록

복사한 저장소에서 **Settings → Secrets and variables → Actions → New repository secret** 을 눌러 두 개를 추가합니다.

| Name | Value |
| --- | --- |
| `DISCORD_TOKEN` | 2단계에서 복사한 봇 토큰 |
| `DISCORD_CHANNEL_ID` | 2단계에서 복사한 채널 ID (숫자) |

## 4. 어떤 카페의 누구를 지켜볼지 정하기

`.github/workflows/cafe.yml` 파일을 열어 **env 부분의 세 줄**만 고치면 됩니다. (연필 아이콘 → 수정)

```yaml
CAFE_CLUB_ID: "여기에_카페_숫자_ID"
CAFE_URL_NAME: "여기에_카페_영문주소"
CAFE_WRITERS: "작성자닉네임1,작성자닉네임2"
```

예를 들어 카페 주소가 `https://cafe.naver.com/mycafe` 이고, `홍길동`님의 글만 받고 싶다면:

```yaml
CAFE_CLUB_ID: "12345678"
CAFE_URL_NAME: "mycafe"
CAFE_WRITERS: "홍길동"
```

- **CAFE_URL_NAME**: `https://cafe.naver.com/` 뒤에 오는 영문 주소입니다.
- **CAFE_WRITERS**: 작성자 **닉네임**을 쉼표로 구분해 여러 명 넣을 수 있습니다.
- **CAFE_PAGES** (선택): 확인할 페이지 수. 기본 `3` = 최신 150건, 최대 `10`.

### 카페 숫자 ID(CAFE_CLUB_ID) 찾는 법

1. 카페의 게시글 하나를 엽니다.
2. 주소창을 보면 `clubid=12345678` 처럼 숫자가 들어 있습니다. **그 숫자가 카페 ID** 입니다.
3. (또는) 카페 페이지에서 `F12` → **Network** 탭 → 목록에서 `clubid` 를 검색해 같은 숫자를 찾습니다.

> ⚠️ 로그인해야 볼 수 있는 **비공개·멤버 전용 카페**는 이 방식(비로그인 조회)으로 읽을 수 없습니다.
> 누구나 볼 수 있는 공개 카페에서만 동작합니다.

## 5. 처음 한 번 수동으로 실행하기

1. 저장소의 **Actions** 탭 → 왼쪽에서 **cafe-watch** 선택
2. **Run workflow** 버튼 → `테스트 메시지만 보내기` 는 그대로 두고 **Run workflow**
3. 초록 체크가 뜨면 성공입니다. 이 첫 실행은 **기존 글을 기록만 하고 알림은 보내지 않습니다.**
4. **테스트 메시지를 받아 보고 싶다면** 같은 방법으로 `테스트 메시지만 보내기` 를 **체크**하고 실행하세요.
   지난 글 하나를 `[테스트]` 표시로 보내며, 찾지 못하면 연결 확인용 메시지를 보냅니다.

이후로는 5분마다 자동으로 확인합니다.

---

## 설정값 정리

| 환경변수 | 필수 | 설명 |
| --- | --- | --- |
| `CAFE_CLUB_ID` | ✅ | 카페 숫자 ID |
| `CAFE_URL_NAME` | ✅ | 카페 영문 주소 |
| `CAFE_WRITERS` | ✅ | 알림 받을 작성자 닉네임 (쉼표 구분) |
| `CAFE_PAGES` | | 확인할 페이지 수 (기본 3) |
| `DISCORD_TOKEN` | ✅ | 디스코드 봇 토큰 (Secrets) |
| `DISCORD_CHANNEL_ID` | ✅ | 알림 받을 채널 ID (Secrets) |

값이 비어 있거나 예시값 그대로면 실행 로그에 무엇을 채워야 하는지 안내가 나옵니다.

## 파일 구성

```
cafe_watch.py                 # 확인 + 알림 코드
state.json                    # 이미 본 글 목록 (봇이 자동으로 갱신·커밋)
.github/workflows/cafe.yml    # 5분마다 실행하는 워크플로 (여기서 카페 설정)
```

## 문제 해결

**설정 전인데 워크플로가 계속 돌아요**
- 정상입니다. 아직 `CAFE_*` 값이 예시 그대로면, 로그에 "설정이 아직 끝나지 않았습니다" 안내만 남기고 조용히 끝납니다(빨간 실패로 쌓이지 않습니다).
- 4단계를 마치면 그때부터 실제로 확인합니다.

**알림이 안 와요**
- Actions 탭에서 실행 기록이 초록 체크인지 확인하세요. 로그에 `알림 대상 0건` 이면 그 사이 새 글이 없었던 것입니다.
- 작성자 닉네임이 실제 카페 닉네임과 **정확히 같아야** 합니다(띄어쓰기 포함). 닉네임을 바꾼 경우도 다시 맞춰 주세요.
- 봇에게 `Send Messages`, `Embed Links`, `Mention @everyone` 권한과 채널 접근 권한이 있는지 확인하세요.

**`HTTP 403` / `Missing Permissions`**
- 봇 권한이 부족합니다. 서버 설정 → 역할에서 위 권한을 켜 주세요.

**5분마다가 아니라 10~20분마다 와요**
- GitHub Actions의 무료 스케줄은 붐빌 때 몇 분에서 수십 분까지 늦어질 수 있습니다. 아래 "더 촘촘하게" 참고.

**저장소를 오래 안 건드리면 멈춰요**
- GitHub은 60일 동안 저장소 활동이 없으면 예약 실행을 끕니다. 이 봇은 `state.json`을 주기적으로 커밋하고,
  글 기록이 없을 때도 7일에 한 번 `heartbeat`를 남겨 스케줄이 꺼지지 않게 합니다.

## 더 촘촘하게: 외부 타이머로 실행 시키기

GitHub 무료 스케줄의 지연이 싫다면, 무료 크론 서비스로 `workflow_dispatch`를 대신 호출할 수 있습니다.
(예: SteadyCron, cron-job.org — 각 서비스 정책은 바뀔 수 있으니 약관을 확인하세요.)

1. GitHub → **Settings → Developer settings → Personal access tokens** 에서
   `repo`(또는 대상 저장소의 `Actions: write`) 권한 토큰을 만듭니다.
2. 크론 서비스에서 아래 주소로 **POST** 요청을 5분마다 보내도록 등록합니다.

```bash
curl -X POST \
  -H "Authorization: Bearer <토큰>" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/<내계정>/naver-cafe-discord-watch/actions/workflows/cafe.yml/dispatches \
  -d '{"ref":"main"}'
```

> 이 토큰은 저장소를 수정할 수 있는 강한 권한입니다. 크론 서비스 계정에서만 쓰고, 새지 않게 관리하세요.
> `cafe.yml`의 `schedule:` 은 지워도 되고, 그대로 두면 GitHub 스케줄과 외부 타이머가 함께 실행됩니다
> (동시 실행은 `concurrency` 설정으로 막혀 있어 글이 두 번 오지 않습니다).

## 참고

- 네이버 카페의 공개 글 목록 API를 읽기 전용으로 사용합니다. 로그인·글쓰기·댓글은 하지 않습니다.
- 카페 쪽에서 응답을 막거나 형식이 바뀌면 동작하지 않을 수 있습니다.
- `CAFE_WRITERS`에 넣은 닉네임이 없거나 카페가 응답하지 않으면, 로그를 확인해 설정을 맞춰 주세요.
