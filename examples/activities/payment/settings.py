from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings


class PaymentSettings(BaseSettings):
    """Payment Activity Worker 설정.

    처리량 제어:
      max_concurrent_activities로 동시 실행 수를 조절하는 것이 기본이다.
      max_activities_per_second는 max_concurrent_activities로 rate를 조절하기
      곤란한 경우, 특히 의존하는 외부 API 서비스에 장애를 유발하지 않도록 하는 목적으로 선별적으로 사용한다.

    테스트 모드:
      프로덕션 Workflow는 여러 Activity로 구성되지만, 테스트 목적에 따라
      두 가지 모드를 사용할 수 있다:

      1. 병목 파악 (enable_single_activity_workflow=True, mock_delay_sec=-1)
         단일 Activity를 실제 클라이언트로 실행하여 처리량과 병목을 측정한다.
         되도록 다른 Temporal 네임스페이스를 사용할 것을 권장한다.

      2. 전체 Workflow 테스트 (enable_single_activity_workflow=False, mock_delay_sec>=0)
         전체 Workflow를 실행하되, 비용이 높거나 준비가 어려운 외부 자원을
         mock으로 대체한다. mock_delay_sec로 실제 처리 지연을 시뮬레이션한다.
    """

    prometheus_bind_port: int = Field(
        9091,
        description=(
            "Port for Temporal SDK Prometheus exporter."
            " Bound to 0.0.0.0 always. Set to 0 or negative to disable exporter."
        ),
        examples=[9091],
    )
    max_concurrent_activities: int = Field(
        10,
        description="Task Queue를 polling하는 최대 동시 작업 수",
        examples=[10],
    )
    max_activities_per_second: float = Field(
        0,
        description="초당 최대 Activity 시작 수. 0: 제한 없음.",
        examples=[0, 5.0, 10.0],
    )
    enable_single_activity_workflow: bool = Field(
        False,
        description="Single Activity Workflow 사용 여부. 단일 Activity 병목 파악을 위해 활성화. 되도록 다른 Temporal 네임스페이스 사용 권장.",
        examples=[False, True],
    )
    mock_delay_sec: float = Field(
        -1,
        description="Activity 처리 지연 시뮬레이션(초). -1: Mock 비활성화(실제 로직 사용), 0: 즉시 응답, 양수: 해당 초만큼 지연 후 응답. 비용이 높은 외부 자원을 대체할 때 사용.",
        examples=[-1, 0, 1.5],
    )
