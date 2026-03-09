"""병목 파악용 단일 Activity Workflow

enable_single_activity_workflow=True 시 Activity Worker에 함께 등록되어
별도의 Workflow Worker 없이 이 Worker만으로 병목 파악 테스트가 가능하다.
되도록 다른 Temporal 네임스페이스를 사용할 것을 권장한다.
"""

from datetime import timedelta

from interface.enumerations import ActivityName, QueueName
from interface.workflow_models import PaymentInput, PaymentOutput
from temporalio import workflow


@workflow.defn(name="single-payment-workflow")
class SinglePaymentWorkflow:
    @workflow.run
    async def run(self, inp: PaymentInput) -> PaymentOutput:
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
