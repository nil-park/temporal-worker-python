"""Shipping Activity 구현"""

import logging

from interface.enumerations import ActivityName
from interface.workflow_models import ShippingInput, ShippingOutput
from temporalio import activity

logger = logging.getLogger(__name__)


@activity.defn(name=ActivityName.SHIPPING.value)
async def process_shipping(inp: ShippingInput) -> ShippingOutput:
    """TODO: 실제 비즈니스 로직 구현"""
    info = activity.info()
    job_id = info.workflow_id or info.activity_id

    logger.info(f"{job_id}: {ActivityName.SHIPPING.value} activity started")

    # TODO: 실제 처리 로직

    logger.info(f"{job_id}: {ActivityName.SHIPPING.value} activity completed")
    return ShippingOutput(tracking_number=f"track_{job_id}", estimated_delivery="2026-03-12")
