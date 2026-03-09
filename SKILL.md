---
name: temporal-worker-python
description: Python 기반 프로젝트에서 Temporal Worker를 새로 생성하거나, Temporal Worker가 포함된 코드에 대해 리뷰, 리팩토링, 또는 코드 일관성 개선을 요청 받았을 때 이 스킬을 사용하세요.
---

## 무시할 파일 목록

### 예시 코드 유지 보수에 필요한 파일 및 디렉토리들

- .venv/
- .vscode/
- tests/
- .gitignore
- .python-version
- Makefile
- pyproject.toml
- pyrightconfig.json
- README.md
- uv.lock

## 레퍼런스

- Temporal Python SDK 공식 문서: https://python.temporal.io/

### 코드 (examples/)

아래 리스트 파일을 모두 읽을 것.

- configs/temporal-dynamic-config.yaml - Self-hosting Temporal Service를 위한 Dynamic Config 설정 예시.
- examples/settings/temporal.py - Temporal Client를 위한 Pydantic BaseSettings 설정 패턴
- examples/workflow-worker/ - Workflow Worker 진입점 및 설정 패턴
- examples/activities/payment/ - Activity Worker 진입점 및 설정, 구현 패턴
- examples/interface/enumerations.py - QueueName, WorkflowName, ActivityName enum 정의
- examples/interface/workflow_models.py - Workflow/Activity 입출력 Pydantic 모델
- examples/interface/workflow_defs/order_workflow.py - Workflow 정의 및 execute 헬퍼 (dict fallback 포함)
- examples/client/starter.py - Client 초기화 및 Workflow 실행 방식
- examples/utils/ - 보조 함수들 레퍼런스 참고
- docker-compose.yml - e2e 테스트를 위한 Docker Compose 환경을 구성할 때 참고.

## 컨벤션

- Self-hosting Temporal Service라면 Heartbeat Dynamic Config 설정 반드시 필요.
- Activity 코드에 heartbeat을 반드시 하나 이상 포함할 것.
- interface, utils, settings 같은 범용 이름의 패키지는 프로젝트 prefix를 붙여서 만든다. (예: myproject_interface, myproject_utils)
- Workflow, Activity, Queue 이름 등은 Enumeration을 활용할 것.
- Pydantic Data Converter를 사용할 것. Workflow Code에서 Activity 출력이 dict 형식일 경우가 있으니, Fallback 코드 참고할 것.
- Settings 클래스(TemporalSettings, Activity/Workflow Worker Settings)는 레퍼런스 코드의 모든 설정 항목을 그대로 유지할 것. 항목을 임의로 누락하지 말 것.

### Activity Worker의 NonRetryableError 에러 활용

- Activity Input 검증 오류를 제외한 모든 오류는 Retryable 권장.

사용법 (`raise ... from ...` 패턴):

```python
raise NonRetryableError from ValueError("Invalid amount: -100")
```

### Activity Worker의 Exception을 Retryable로 만들기

- Activity 샘플 코드의 BENIGN 카테고리를 사용하는 패턴을 따를 것

### Entry Point 패턴

모든 워커의 `__main__.py`는 동일한 구조를 따름:

```python
async def main():
    # 1. Settings 로드
    # 2. Logger 설정
    # 3. Prometheus 초기화 (선택)
    # 4. 전역 클라이언트 초기화 (Activity Worker만)
    # 5. Temporal 서버 연결
    # 6. Worker 시작 + wait_for_shutdown
    # 7. 리소스 정리 (finally)

def async_run():
    asyncio.run(main())
```
