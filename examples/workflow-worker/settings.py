from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings


class OrderWorkflowSettings(BaseSettings):
    """Workflow Worker별 고유 설정."""

    prometheus_bind_port: int = Field(
        9091,
        description=(
            "Port for Temporal SDK Prometheus exporter."
            " Bound to 0.0.0.0 always. Set to 0 or negative to disable exporter."
        ),
        examples=[9091],
    )
    max_concurrent_workflow_tasks: int = Field(
        10,
        description="Workflow 실행을 위해 Queue를 polling하는 최대 동시 작업 수",
        examples=[10],
    )
