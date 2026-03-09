"""Payment Activity 구현

에러 처리 전략:
- NonRetryableError: 재시도해도 실패하는 오류 (입력 검증 등) → non_retryable=True로 즉시 실패
- 일반 Exception: 일시적 실패 → BENIGN 카테고리 + non_retryable=False로 Temporal 재시도 유도
  (BENIGN 없이 ApplicationError를 raise하면 재시도 없이 바로 실패 처리됨)
"""

import logging

from interface.enumerations import ActivityName
from interface.workflow_models import PaymentInput, PaymentOutput
from temporalio import activity
from temporalio.exceptions import ApplicationError, ApplicationErrorCategory
from utils.exceptions import NonRetryableError

logger = logging.getLogger(__name__)


async def _process_payment(inp: PaymentInput, job_id: str) -> PaymentOutput:
    """비즈니스 로직 - Activity 데코레이터 밖에서 구현하여 단위 테스트 용이하게 함"""
    if inp.amount <= 0:
        raise NonRetryableError from ValueError(f"Invalid amount: {inp.amount}")

    if activity.in_activity():
        activity.heartbeat("processing_payment")

    # TODO: 실제 처리 로직
    transaction_id = f"txn_{job_id}_{inp.order_id}"

    return PaymentOutput(transaction_id=transaction_id, status="completed")


@activity.defn(name=ActivityName.PAYMENT.value)
async def process_payment(inp: PaymentInput) -> PaymentOutput:
    """Payment Activity 진입점"""
    info = activity.info()
    job_id = info.workflow_id or info.activity_id

    try:
        logger.info(f"{job_id}: {ActivityName.PAYMENT.value} activity started")
        data = await _process_payment(inp, job_id)
        logger.info(f"{job_id}: {ActivityName.PAYMENT.value} activity completed")
        return data

    except NonRetryableError as e:
        original = e.__cause__ or e
        logger.exception(f"{job_id}: {ActivityName.PAYMENT.value} activity failed (non-retryable)")
        raise ApplicationError(
            str(original)[:200],
            non_retryable=True,
        )

    except Exception as e:
        logger.exception(f"{job_id}: {ActivityName.PAYMENT.value} activity failed")
        raise ApplicationError(
            repr(e),
            category=ApplicationErrorCategory.BENIGN,
            non_retryable=False,
        )
