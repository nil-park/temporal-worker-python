from enum import StrEnum


class QueueName(StrEnum):
    WORKFLOW = "order-workflow-q"
    PAYMENT = "payment-q"
    SHIPPING = "shipping-q"


class WorkflowName(StrEnum):
    ORDER = "order-workflow"


class ActivityName(StrEnum):
    PAYMENT = "payment"
    SHIPPING = "shipping"
