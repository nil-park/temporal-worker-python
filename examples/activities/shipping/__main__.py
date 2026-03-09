"""Shipping Activity Worker 진입점

enable_single_activity_workflow=True 시 단일 Activity Workflow를 함께 등록하여
별도의 Workflow Worker 없이 이 Worker만으로 병목 파악 테스트가 가능하다.
되도록 다른 Temporal 네임스페이스를 사용할 것을 권장한다.
"""

import asyncio
import logging

from interface.enumerations import QueueName
from settings.temporal import TemporalSettings
from temporalio.client import Client
from temporalio.contrib.pydantic import pydantic_data_converter
from temporalio.runtime import PrometheusConfig, Runtime, TelemetryConfig
from temporalio.worker import Worker
from utils.graceful_shutdown import wait_for_shutdown

from .activity import process_shipping
from .settings import ShippingSettings
from .workflow import SingleShippingWorkflow

logger = logging.getLogger("main")


async def main():
    settings = ShippingSettings()  # type: ignore
    temporal_settings = TemporalSettings()  # type: ignore

    runtime = None
    if settings.prometheus_bind_port > 0:
        bind = f"0.0.0.0:{settings.prometheus_bind_port}"
        runtime = Runtime(
            telemetry=TelemetryConfig(
                metrics=PrometheusConfig(bind_address=bind),
            )
        )

    try:
        logger.info(f"Connecting to temporal server: {temporal_settings.target}")
        client = await Client.connect(
            temporal_settings.target,
            namespace=temporal_settings.namespace,
            data_converter=pydantic_data_converter,
            tls=temporal_settings.build_tls_config(),
            runtime=runtime,
        )

        async with Worker(
            client,
            task_queue=QueueName.SHIPPING.value,
            activities=[process_shipping],
            max_concurrent_activities=settings.max_concurrent_activities,
            workflows=[SingleShippingWorkflow] if settings.enable_single_activity_workflow else [],
            max_concurrent_workflow_tasks=10 if settings.enable_single_activity_workflow else None,
        ):
            await wait_for_shutdown(logger)

    finally:
        logger.info("Cleaning up resources...")


def async_run():
    asyncio.run(main())
