"""Shipping Activity Worker 진입점"""

import asyncio
import logging

from interface.enumerations import QueueName
from settings.temporal import TemporalSettings
from temporalio.client import Client
from temporalio.contrib.pydantic import pydantic_data_converter
from temporalio.runtime import PrometheusConfig, Runtime, TelemetryConfig
from temporalio.worker import Worker
from utils.graceful_shutdown import wait_for_shutdown

from ..interface.workflow_defs.order_workflow import OrderWorkflow
from .settings import OrderWorkflowSettings

logger = logging.getLogger("main")


async def main():
    settings = OrderWorkflowSettings()  # type: ignore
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
            task_queue=QueueName.WORKFLOW.value,
            workflows=[OrderWorkflow],
            max_concurrent_workflow_tasks=settings.max_concurrent_workflow_tasks,
        ):
            await wait_for_shutdown(logger)

    finally:
        logger.info("Cleaning up resources...")


def async_run():
    asyncio.run(main())
