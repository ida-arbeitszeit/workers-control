from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum, auto
from typing import Optional
from uuid import UUID

from workers_control.core.control_thresholds import ControlThresholds
from workers_control.core.datetime_service import DatetimeService
from workers_control.core.records import Company, Member, Plan, Transfer
from workers_control.core.repositories import DatabaseGateway
from workers_control.core.services.compensation_transfers import (
    CompensationTransferService,
)
from workers_control.core.services.price_calculator import PriceCalculator
from workers_control.core.transfers import TransferType


class RejectionReason(Enum):
    plan_inactive = auto()
    plan_not_found = auto()
    insufficient_balance = auto()
    consumer_does_not_exist = auto()
    already_registered = auto()


@dataclass
class RegisterPrivateConsumptionRequest:
    consumer: UUID
    plan: UUID
    amount: int
    consumption_id: UUID


@dataclass
class RegisterPrivateConsumptionResponse:
    rejection_reason: Optional[RejectionReason]

    @property
    def is_accepted(self) -> bool:
        return self.rejection_reason is None


@dataclass
class RegisterPrivateConsumption:
    control_thresholds: ControlThresholds
    datetime_service: DatetimeService
    price_calculator: PriceCalculator
    database_gateway: DatabaseGateway
    compensation_transfer_service: CompensationTransferService

    def register_private_consumption(
        self, request: RegisterPrivateConsumptionRequest
    ) -> RegisterPrivateConsumptionResponse:
        if (
            self.database_gateway.get_private_consumptions()
            .with_id(request.consumption_id)
            .first()
        ):
            return RegisterPrivateConsumptionResponse(
                rejection_reason=RejectionReason.already_registered
            )
        plan_and_planner = self._get_plan_and_planner(request)
        if isinstance(plan_and_planner, RejectionReason):
            return RegisterPrivateConsumptionResponse(rejection_reason=plan_and_planner)
        plan, planner = plan_and_planner
        consumer = self._get_consumer(request)
        if isinstance(consumer, RejectionReason):
            return RegisterPrivateConsumptionResponse(rejection_reason=consumer)
        price_per_unit = self.price_calculator.calculate_price(plan.id)
        consumption_transfer = self._create_private_consumption_transfer(
            debit_account=consumer.account,
            credit_account=planner.product_account,
            value=price_per_unit * request.amount,
        )
        if isinstance(consumption_transfer, RejectionReason):
            return RegisterPrivateConsumptionResponse(
                rejection_reason=consumption_transfer
            )
        compensation_transfer = self._get_compensation_transfer_if_any(
            plan_id=plan.id,
            planner_product_account=planner.product_account,
            cost_per_unit=plan.cost_per_unit(),
            price_per_unit=price_per_unit,
            consumed_amount=request.amount,
        )
        self.database_gateway.create_private_consumption(
            id=request.consumption_id,
            amount=request.amount,
            plan=plan.id,
            transfer_of_private_consumption=consumption_transfer.id,
            transfer_of_compensation=compensation_transfer,
        )
        return RegisterPrivateConsumptionResponse(rejection_reason=None)

    def _get_plan_and_planner(
        self, request: RegisterPrivateConsumptionRequest
    ) -> tuple[Plan, Company] | RejectionReason:
        plan = self._get_active_plan(request)
        if isinstance(plan, RejectionReason):
            return plan
        planner = self.database_gateway.get_companies().with_id(plan.planner).first()
        assert planner  # Each plan has a planner.
        return plan, planner

    def _get_consumer(
        self, request: RegisterPrivateConsumptionRequest
    ) -> Member | RejectionReason:
        consumer = self.database_gateway.get_members().with_id(request.consumer).first()
        if consumer is None:
            return RejectionReason.consumer_does_not_exist
        return consumer

    def _create_private_consumption_transfer(
        self,
        debit_account: UUID,
        credit_account: UUID,
        value: Decimal,
    ) -> Transfer | RejectionReason:
        if not self._is_account_balance_sufficient(value, debit_account):
            return RejectionReason.insufficient_balance
        transfer = self.database_gateway.create_transfer(
            date=self.datetime_service.now(),
            debit_account=debit_account,
            credit_account=credit_account,
            value=value,
            type=TransferType.private_consumption,
        )
        return transfer

    def _is_account_balance_sufficient(
        self, transfer_value: Decimal, account: UUID
    ) -> bool:
        if transfer_value <= 0:
            return True
        allowed_overdraw = (
            self.control_thresholds.get_allowed_overdraw_of_member_account()
        )
        if allowed_overdraw is None:
            return True
        account_balance = self._get_account_balance(account)
        if account_balance is None:
            return False
        if transfer_value > account_balance + allowed_overdraw:
            return False
        return True

    def _get_account_balance(self, account: UUID) -> Optional[Decimal]:
        result = (
            self.database_gateway.get_accounts()
            .with_id(account)
            .joined_with_balance()
            .first()
        )
        if result:
            return result[1]
        else:
            return None

    def _get_active_plan(
        self, request: RegisterPrivateConsumptionRequest
    ) -> Plan | RejectionReason:
        now = self.datetime_service.now()
        plan = self.database_gateway.get_plans().with_id(request.plan).first()
        if plan is None:
            return RejectionReason.plan_not_found
        if not plan.is_active_as_of(now):
            return RejectionReason.plan_inactive
        return plan

    def _get_compensation_transfer_if_any(
        self,
        plan_id: UUID,
        planner_product_account: UUID,
        cost_per_unit: Decimal,
        price_per_unit: Decimal,
        consumed_amount: int,
    ) -> UUID | None:
        collaboration = (
            self.database_gateway.get_collaborations().of_plan(plan_id).first()
        )
        if not collaboration:
            return None
        return self.compensation_transfer_service.create_compensation_transfer(
            price_per_unit=price_per_unit,
            cost_per_unit=cost_per_unit,
            consumed_amount=consumed_amount,
            planner_product_account=planner_product_account,
            collaboration_account=collaboration.account,
        )
