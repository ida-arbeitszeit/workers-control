from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum, auto
from typing import Optional
from uuid import UUID

from workers_control.core.control_thresholds import ControlThresholds
from workers_control.core.datetime_service import DatetimeService
from workers_control.core.records import SocialAccounting
from workers_control.core.repositories import DatabaseGateway
from workers_control.core.services.payout_factor import PayoutFactorService
from workers_control.core.transfers import TransferType


class RejectionReason(Enum):
    basic_service_not_found = auto()
    consumer_does_not_exist = auto()
    insufficient_balance = auto()
    consumer_is_provider = auto()
    already_registered = auto()


@dataclass
class RegisterPrivateConsumptionOfBasicServiceRequest:
    consumer: UUID
    basic_service: UUID
    amount: Decimal
    consumption_id: UUID


@dataclass
class RegisterPrivateConsumptionOfBasicServiceResponse:
    rejection_reason: Optional[RejectionReason]

    @property
    def is_accepted(self) -> bool:
        return self.rejection_reason is None


@dataclass
class RegisterPrivateConsumptionOfBasicServiceInteractor:
    control_thresholds: ControlThresholds
    datetime_service: DatetimeService
    database_gateway: DatabaseGateway
    payout_factor_service: PayoutFactorService
    social_accounting: SocialAccounting

    def execute(
        self, request: RegisterPrivateConsumptionOfBasicServiceRequest
    ) -> RegisterPrivateConsumptionOfBasicServiceResponse:
        if (
            self.database_gateway.get_private_consumptions_of_basic_service()
            .with_id(request.consumption_id)
            .first()
        ):
            return RegisterPrivateConsumptionOfBasicServiceResponse(
                rejection_reason=RejectionReason.already_registered
            )
        basic_service = (
            self.database_gateway.get_basic_services()
            .with_id(request.basic_service)
            .first()
        )
        if basic_service is None:
            return RegisterPrivateConsumptionOfBasicServiceResponse(
                rejection_reason=RejectionReason.basic_service_not_found
            )
        consumer = self.database_gateway.get_members().with_id(request.consumer).first()
        if consumer is None:
            return RegisterPrivateConsumptionOfBasicServiceResponse(
                rejection_reason=RejectionReason.consumer_does_not_exist
            )
        if consumer.id == basic_service.provider:
            return RegisterPrivateConsumptionOfBasicServiceResponse(
                rejection_reason=RejectionReason.consumer_is_provider
            )
        provider = (
            self.database_gateway.get_members().with_id(basic_service.provider).first()
        )
        assert provider
        if not self._is_account_balance_sufficient(request.amount, consumer.account):
            return RegisterPrivateConsumptionOfBasicServiceResponse(
                rejection_reason=RejectionReason.insufficient_balance
            )
        now = self.datetime_service.now()
        fic = self.payout_factor_service.calculate_current_payout_factor()
        transfer_of_consumption = self.database_gateway.create_transfer(
            date=now,
            debit_account=consumer.account,
            credit_account=provider.account,
            value=request.amount,
            type=TransferType.private_consumption_of_basic_service,
        )
        transfer_of_taxes = self.database_gateway.create_transfer(
            date=now,
            debit_account=provider.account,
            credit_account=self.social_accounting.account_psf,
            value=request.amount * (Decimal(1) - fic),
            type=TransferType.taxes,
        )
        self.database_gateway.create_private_consumption_of_basic_service(
            id=request.consumption_id,
            basic_service=basic_service.id,
            transfer_of_consumption=transfer_of_consumption.id,
            transfer_of_taxes=transfer_of_taxes.id,
        )
        return RegisterPrivateConsumptionOfBasicServiceResponse(rejection_reason=None)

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
