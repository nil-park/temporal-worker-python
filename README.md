# temporal-worker-python

Python으로 Temporal Worker를 구현할 때 사용할 패턴과 고려 사항을 AI Agent에게 알려주기 위한 리포지토리.

## Claude Code 설정

```bash
mkdir -p ~/.claude/skills
cd ~/.claude/skills
git clone <이 리포지토리>
```

## 테스트 환경 세팅

### 사전 요구 사항

- Docker & Docker Compose
- [uv](https://docs.astral.sh/uv/getting-started/installation)

### 의존성 설치

```bash
uv sync
```

## 린팅 및 테스트

```bash
make format
```

## TODO

- [ ] Liveness Probe 패턴 추가
- [ ] Worker 시작 시 초기 커넥션 체크 패턴 추가
- [ ] 외부 API 전역 클라이언트 패턴 추가 (커넥션풀 관리)
