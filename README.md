# 네이버 카페 새 글 → 디스코드 알림

네이버 카페에서 **특정 작성자**가 새 글을 올리면 디스코드 채널로 알려 주는 봇입니다.
내 컴퓨터를 켜 둘 필요 없이 **GitHub Actions**가 5분마다 확인합니다. (무료)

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
| 원문 링크 | 임베드 **제목을 클릭** | **[ 링크 ↗ ] 버튼** |
| 추천 | 처음이거나 빨리 쓰고 싶을 때 | 버튼까지 깔끔하게 받고 싶을 때 |

> 둘 다 등록하면 **봇 토큰 방식만** 실행되고 웹훅 쪽은 쉽니다(알림이 두 번 오지 않습니다).

## 공통 기능

- 네이버 카페 최신 글(기본 최신 150건)을 5분마다 확인합니다.
- 지켜보는 작성자(닉네임)의 **새 글만** 골라 디스코드로 보냅니다.
  - `@everyone` 멘션 + 제목·썸네일 임베드 + 원문 링크
- 이미 보낸 글은 `state.json`에 기록해 두고 **다시 보내지 않습니다.**
- 처음 켤 때는 기존 글을 **알림 없이 기록만** 하므로, 시작하자마자 지난 글이 우르르 오지 않습니다.
- 확인 페이지를 늘려도 예전 글이 새 글처럼 몰려오지 않게 처리합니다.
- 아직 설정을 안 했으면 실행 로그에 무엇을 채워야 하는지 안내만 남기고 **조용히 끝납니다**(빨간 실패로 쌓이지 않습니다).

## 바로 시작하기

- **가장 쉬운 길** → [webhook/README.md](webhook/README.md) — 웹훅 URL 하나만 등록
- **링크 버튼까지** → [bot/README.md](bot/README.md) — 디스코드 봇 토큰 등록

두 설명서 모두 저장소 복사부터 최초 실행, 외부 타이머(SteadyCron) 설정까지 혼자서 끝낼 수 있게 적어 두었습니다.

## 파일 구조

```
webhook/
  cafe_watch.py      # 웹훅 전용 코드 (DISCORD_WEBHOOK_URL)
  state.json         # 이미 본 글 목록 (봇이 자동으로 갱신·커밋)
  README.md          # 웹훅 방식 설명서
bot/
  cafe_watch.py      # 봇 토큰 전용 코드 (DISCORD_TOKEN + DISCORD_CHANNEL_ID, [ 링크 ↗ ] 버튼)
  state.json         # 이미 본 글 목록
  README.md          # 봇 토큰 방식 설명서
.github/workflows/
  cafe-webhook.yml   # 웹훅 방식 5분 스케줄 (여기서 카페 설정)
  cafe-bot.yml       # 봇 토큰 방식 5분 스케줄 (여기서 카페 설정)
```

## 참고

- 네이버 카페의 공개 글 목록 API를 읽기 전용으로 사용합니다. 로그인·글쓰기·댓글은 하지 않습니다.
- 누구나 볼 수 있는 **공개 카페**에서만 동작합니다. (로그인이 필요한 카페는 읽을 수 없습니다)
- 카페 쪽에서 응답을 막거나 형식이 바뀌면 동작하지 않을 수 있습니다.

## 📄 라이선스

이 저장소의 **코드는 커스텀 라이선스**를 따릅니다. — `Panda-LrOr7l Custom Source License (Non-Publication, Attribution Required)` · `Copyright (c) 2026 panda-lror7l`
전문은 [LICENSE](LICENSE)에 있으며, 요약하면 다음과 같습니다.

- **허용** — 비상업적·개인적 목적에 한해 **사용 · 복사 · 수정 · 병합**
- **금지** — 원작자의 사전 서면 허가 없는 **출판**(인쇄물·전자책·상업용 패키지·유료 서비스 등)과 상업적·영리적 판매·제공
- **배포 시** — 비상업적 공유라도 원작자(`panda-lror7l`) 표시, 원본 저장소 출처, 라이선스 전문을 그대로 함께 표시
- **위반 시** — 부여된 권리가 즉시 자동 종료
