"""Temporal Client 초기화 및 Workflow 시작 예시

핵심 패턴:
1. pydantic_data_converter로 Pydantic 모델 자동 직렬화
2. TLS 설정은 TemporalSettings에서 build_tls_config()으로 생성
3. KeepAliveConfig로 idle connection 유지
"""

from datetime import timedelta

from interface.enumerations import QueueName
from interface.workflow_defs.order_workflow import OrderWorkflow
from interface.workflow_models import OrderInput
from settings.temporal import TemporalSettings
from temporalio.client import Client
from temporalio.contrib.pydantic import pydantic_data_converter
from temporalio.service import KeepAliveConfig


async def start_order_workflow():
    """Workflow를 시작하는 예시 코드"""
    settings = TemporalSettings()  # type: ignore

    client = await Client.connect(
        settings.target,
        namespace=settings.namespace,
        data_converter=pydantic_data_converter,
        tls=settings.build_tls_config(),
        keep_alive_config=KeepAliveConfig(
            interval_millis=20000,
            timeout_millis=90000,
        ),
    )

    result = await client.start_workflow(
        OrderWorkflow.run,
        OrderInput(
            order_id="order-123",
            amount=50000,
            currency="KRW",
            shipping_address="서울시 강남구",
        ),
        id="order-workflow-123",
        task_queue=QueueName.WORKFLOW.value,
        execution_timeout=timedelta(hours=1),
    )
    print(f"Workflow started: {result}")
