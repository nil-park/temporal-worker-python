from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings


class ShippingSettings(BaseSettings):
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
