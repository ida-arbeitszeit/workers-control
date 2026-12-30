from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import Enum, auto
from typing import Union
from uuid import UUID

from workers_control.core.interactors.register_hours_worked import (
    RegisterHoursWorkedRequest,
)
from workers_control.web.request import Request
from workers_control.web.session import Session


@dataclass
class ControllerRejection:
    class RejectionReason(Enum):
        invalid_input = auto()
        negative_amount = auto()
        invalid_form_id = auto()

    reason: RejectionReason


@dataclass
class RegisterHoursWorkedController:
    session: Session

    def create_interactor_request(
        self, request: Request
    ) -> Union[RegisterHoursWorkedRequest, ControllerRejection]:
        company_uuid = self.session.get_current_user()
        worker_id = request.get_form("member_id")
        amount_str = request.get_form("amount")
        if not all([company_uuid, worker_id, amount_str]):
            return ControllerRejection(
                reason=ControllerRejection.RejectionReason.invalid_input
            )
        assert company_uuid
        assert worker_id
        assert amount_str

        try:
            worker_uuid = UUID(worker_id.strip())
            amount = Decimal(amount_str)
        except (ValueError, InvalidOperation):
            return ControllerRejection(
                reason=ControllerRejection.RejectionReason.invalid_input
            )

        if amount < 0:
            return ControllerRejection(
                reason=ControllerRejection.RejectionReason.negative_amount
            )

        try:
            registered_hours_worked_id = UUID(
                request.get_form("registered_hours_worked_id") or ""
            )
        except ValueError:
            return ControllerRejection(
                reason=ControllerRejection.RejectionReason.invalid_form_id
            )

        return RegisterHoursWorkedRequest(
            company_id=company_uuid,
            worker_id=worker_uuid,
            hours_worked=amount,
            registered_hours_worked_id=registered_hours_worked_id,
        )
