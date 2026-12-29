from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4

from workers_control.core.interactors.register_private_consumption_of_basic_service import (
    RegisterPrivateConsumptionOfBasicServiceRequest,
)
from workers_control.web.forms import RegisterPrivateConsumptionOfBasicServiceForm
from workers_control.web.request import Request
from workers_control.web.session import Session
from workers_control.web.translator import Translator
from workers_control.web.url_index import UrlIndex
from workers_control.web.www.controllers.register_private_consumption_of_basic_service_form_validator import (
    RegisterPrivateConsumptionOfBasicServiceFormValidator as Validator,
)
from workers_control.web.www.response import Redirect


@dataclass
class FormError:
    form: RegisterPrivateConsumptionOfBasicServiceForm


ImportFormDataResult = (
    RegisterPrivateConsumptionOfBasicServiceRequest | Redirect | FormError
)


@dataclass
class RegisterPrivateConsumptionOfBasicServiceController:
    translator: Translator
    session: Session
    url_index: UrlIndex
    validator: Validator

    def import_form_data(self, request: Request) -> ImportFormDataResult:
        basic_service_id: UUID
        amount: Decimal
        consumption_id: UUID
        basic_service_id_errors: list[str] = []
        amount_errors: list[str] = []
        general_errors: list[str] = []
        match self.validator.validate_basic_service_id_string(
            request.get_form("basic_service_id") or ""
        ):
            case UUID() as basic_service_id:
                pass
            case list() as basic_service_id_errors:
                pass
        match self.validator.validate_amount_string(request.get_form("amount") or ""):
            case Decimal() as amount:
                pass
            case list() as amount_errors:
                pass
        match self.validator.validate_consumption_id_string(
            request.get_form("consumption_id") or ""
        ):
            case UUID() as consumption_id:
                pass
            case list() as general_errors:
                pass
        if basic_service_id_errors or amount_errors or general_errors:
            return self.create_form_error(
                request,
                basic_service_id_errors=basic_service_id_errors,
                amount_errors=amount_errors,
                general_errors=general_errors,
            )
        match self.session.get_current_user():
            case None:
                return Redirect(url=self.url_index.get_member_login_url())
            case UUID() as user_id:
                return RegisterPrivateConsumptionOfBasicServiceRequest(
                    consumer=user_id,
                    basic_service=basic_service_id,
                    amount=amount,
                    consumption_id=consumption_id,
                )

    def create_form_error(
        self,
        request: Request,
        *,
        basic_service_id_errors: list[str] | None = None,
        amount_errors: list[str] | None = None,
        general_errors: list[str] | None = None,
    ) -> FormError:
        if basic_service_id_errors is None:
            basic_service_id_errors = []
        if amount_errors is None:
            amount_errors = []
        if general_errors is None:
            general_errors = []
        return FormError(
            form=RegisterPrivateConsumptionOfBasicServiceForm(
                basic_service_id_value=request.get_form("basic_service_id") or "",
                basic_service_id_errors=basic_service_id_errors,
                amount_value=request.get_form("amount") or "",
                amount_errors=amount_errors,
                consumption_id_value=self._consumption_id_for_next_attempt(request),
                general_errors=general_errors,
            )
        )

    def _consumption_id_for_next_attempt(self, request: Request) -> str:
        match self.validator.validate_consumption_id_string(
            request.get_form("consumption_id") or ""
        ):
            case UUID() as consumption_id:
                return str(consumption_id)
            case _:
                return str(uuid4())
