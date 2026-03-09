"""Workflow 정의 예시 - 순차 Activity 실행 패턴

핵심 패턴:
1. @workflow.defn으로 클래스 정의, @workflow.run으로 진입점 정의
2. Activity는 execute_* 헬퍼 함수를 통해 실행
3. 각 단계에서 실패 시 에러를 전파하되, 필요하면 후속 처리(예: finalizer) 실행
4. Workflow 코드는 결정론적이어야 함 (I/O, 랜덤, 시간 직접 사용 금지)
5. sandbox 외부 모듈 import 시 with workflow.unsafe.imports_passed_through() 사용
"""

import logging
from datetime import timedelta

from temporalio import workflow

from ..enumerations import ActivityName, QueueName, WorkflowName
from ..workflow_models import (
    OrderInput,
    PaymentInput,
    PaymentOutput,
    ShippingInput,
    ShippingOutput,
)

logger = logging.getLogger(__name__)


async def execute_payment(inp: PaymentInput) -> PaymentOutput:
    """pydantic_data_converter 설정에도 응답이 dict로 올 수 있어 model_validate로 보정"""
    resp = await workflow.execute_activity(
        ActivityName.PAYMENT.value,
        inp,
        schedule_to_close_timeout=timedelta(days=1),
        heartbeat_timeout=timedelta(seconds=120),
        task_queue=QueueName.PAYMENT.value,
    )
    if isinstance(resp, dict):
        return PaymentOutput.model_validate(resp)
    return resp


async def execute_shipping(inp: ShippingInput) -> ShippingOutput:
    resp = await workflow.execute_activity(
        ActivityName.SHIPPING.value,
        inp,
        schedule_to_close_timeout=timedelta(days=1),
        heartbeat_timeout=timedelta(seconds=120),
        task_queue=QueueName.SHIPPING.value,
    )
    if isinstance(resp, dict):
        return ShippingOutput.model_validate(resp)
    return resp


@workflow.defn(name=WorkflowName.ORDER.value)
class OrderWorkflow:
    @workflow.run
    async def run(self, inp: OrderInput) -> ShippingOutput:
        # Step 1: Payment
        payment_inp = PaymentInput(
            order_id=inp.order_id,
            amount=inp.amount,
            currency=inp.currency,
        )
        payment_data = await execute_payment(payment_inp)

        # Step 2: Shipping
        shipping_inp = ShippingInput(
            order_id=inp.order_id,
            transaction_id=payment_data.transaction_id,
            address=inp.shipping_address,
        )
        shipping_data = await execute_shipping(shipping_inp)

        return shipping_data
