from dataclasses import dataclass, field
from typing import Protocol

from workers_control.web.forms.fields import FormField


class RequestEmailAddressChangeForm(Protocol):
    @property
    def new_email_field(self) -> FormField[str]: ...

    @property
    def current_password_field(self) -> FormField[str]: ...


class ChangeUserNameForm(Protocol):
    @property
    def new_name_field(self) -> FormField[str]: ...

    @property
    def current_password_field(self) -> FormField[str]: ...


class LoginMemberForm(Protocol):
    def email_field(self) -> FormField[str]: ...

    def password_field(self) -> FormField[str]: ...

    def remember_field(self) -> FormField[bool]: ...


class LoginCompanyForm(Protocol):
    def email_field(self) -> FormField[str]: ...

    def password_field(self) -> FormField[str]: ...

    def remember_field(self) -> FormField[bool]: ...


class LogInAccountantForm(Protocol):
    def email_field(self) -> FormField[str]: ...

    def password_field(self) -> FormField[str]: ...

    def remember_field(self) -> FormField[bool]: ...


@dataclass(kw_only=True)
class DraftForm:
    product_name_value: str
    description_value: str
    timeframe_value: str
    unit_of_distribution_value: str
    amount_value: str
    means_cost_value: str
    resource_cost_value: str
    labour_cost_value: str
    is_public_plan_value: str

    product_name_errors: list[str] = field(default_factory=list)
    description_errors: list[str] = field(default_factory=list)
    timeframe_errors: list[str] = field(default_factory=list)
    unit_of_distribution_errors: list[str] = field(default_factory=list)
    amount_errors: list[str] = field(default_factory=list)
    means_cost_errors: list[str] = field(default_factory=list)
    resource_cost_errors: list[str] = field(default_factory=list)
    labour_cost_errors: list[str] = field(default_factory=list)
    is_public_plan_errors: list[str] = field(default_factory=list)
    general_errors: list[str] = field(default_factory=list)


class RegisterProductiveConsumptionForm(Protocol):
    def amount_field(self) -> FormField[str]: ...

    def plan_id_field(self) -> FormField[str]: ...

    def type_of_consumption_field(self) -> FormField[str]: ...

    def consumption_id_field(self) -> FormField[str]: ...


@dataclass(kw_only=True)
class RegisterForm:
    email_value: str
    name_value: str
    email_errors: list[str] = field(default_factory=list)
    name_errors: list[str] = field(default_factory=list)
    password_errors: list[str] = field(default_factory=list)
    repeat_password_errors: list[str] = field(default_factory=list)


class RequestCoordinationTransferForm(Protocol):
    def candidate_field(self) -> FormField[str]: ...

    def collaboration_field(self) -> FormField[str]: ...


@dataclass(kw_only=True)
class RegisterPrivateConsumptionForm:
    plan_id_value: str
    amount_value: str
    consumption_id_value: str
    plan_id_errors: list[str] = field(default_factory=list)
    amount_errors: list[str] = field(default_factory=list)
    general_errors: list[str] = field(default_factory=list)


@dataclass(kw_only=True)
class RegisterPrivateConsumptionOfBasicServiceForm:
    basic_service_id_value: str
    amount_value: str
    consumption_id_value: str
    basic_service_id_errors: list[str] = field(default_factory=list)
    amount_errors: list[str] = field(default_factory=list)
    general_errors: list[str] = field(default_factory=list)


@dataclass(kw_only=True)
class RegisterProductiveConsumptionOfBasicServiceForm:
    basic_service_id_value: str
    amount_value: str
    consumption_id_value: str
    basic_service_id_errors: list[str] = field(default_factory=list)
    amount_errors: list[str] = field(default_factory=list)
    general_errors: list[str] = field(default_factory=list)


@dataclass
class InviteWorkerToCompanyForm:
    worker_id_value: str
    worker_id_errors: list[str] = field(default_factory=list)


@dataclass(kw_only=True)
class RequestCollaborationForm:
    plan_id_value: str
    collaboration_id_value: str
    plan_id_errors: list[str] = field(default_factory=list)
    collaboration_id_errors: list[str] = field(default_factory=list)
    general_errors: list[str] = field(default_factory=list)


@dataclass(kw_only=True)
class QueryOffersForm:
    search_value: str
    select_value: str
    radio_value: str
    include_expired_plans_value: bool
    include_basic_services_value: bool


@dataclass(kw_only=True)
class QueryCompaniesForm:
    search_value: str
    select_value: str
