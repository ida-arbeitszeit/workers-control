from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Generic, Iterable, Iterator, Optional, Protocol, Self, Tuple, TypeVar
from uuid import UUID

from workers_control.core import records
from workers_control.core.transfers import TransferType

T = TypeVar("T", covariant=True)


class QueryResult(Protocol, Generic[T]):
    def __iter__(self) -> Iterator[T]: ...

    def limit(self, n: int) -> Self: ...

    def offset(self, n: int) -> Self: ...

    def first(self) -> Optional[T]: ...

    def __len__(self) -> int: ...


class DatabaseUpdate(Protocol):
    def perform(self) -> int:
        """Peform the update and return the number of records/rows
        affected.
        """


class PlanResult(QueryResult[records.Plan], Protocol):
    def ordered_by_creation_date(self, ascending: bool = ...) -> Self: ...

    def ordered_by_approval_date(self, ascending: bool = ...) -> Self: ...

    def ordered_by_rejection_date(self, ascending: bool = ...) -> Self: ...

    def ordered_by_planner_name(self, ascending: bool = ...) -> Self: ...

    def with_id_containing(self, query: str) -> Self: ...

    def with_product_name_containing(self, query: str) -> Self: ...

    def that_are_approved(self) -> Self: ...

    def that_are_rejected(self) -> Self: ...

    def that_were_approved_before(self, timestamp: datetime) -> Self:
        """Plans that were approved exactly at `timestamp` should also
        be included in the result.
        """

    def that_will_expire_after(self, timestamp: datetime) -> Self:
        """Plans that will expire exactly on the specified timestamp
        should not be included in the result.
        """

    def that_are_expired_as_of(self, timestamp: datetime) -> Self:
        """Plans that will be expired by a given timestamp."""

    def that_are_productive(self) -> Self: ...

    def that_are_public(self) -> Self: ...

    def that_are_collaborating(self) -> Self: ...

    def planned_by(self, *company: UUID) -> Self: ...

    def with_id(self, *id_: UUID) -> Self: ...

    def without_completed_review(self) -> Self: ...

    def with_open_collaboration_request(
        self, *, collaboration: Optional[UUID] = ...
    ) -> Self: ...

    def that_are_in_same_collaboration_as(self, plan: UUID) -> Self:
        """Returns all plans that are part of the same collaboration as
        the plan specified by the UUID argument, including the plan
        itself. If the plan is not part of any collaboration then the
        result will be empty.
        """

    def that_are_part_of_collaboration(self, *collaboration: UUID) -> Self:
        """If no collaborations are specified, then the repository
        should return plans that are part of any collaboration.
        """

    def that_request_collaboration_with_coordinator(self, *company: UUID) -> Self:
        """If no companies are specified then the repository should
        return all plans that request collaboration with any
        coordinator.
        """

    def get_statistics(self) -> records.PlanningStatistics:
        """Return aggregate planning information for all plans
        included in a result set.
        """

    def joined_with_planner_and_collaboration(self) -> QueryResult[
        Tuple[
            records.Plan,
            records.Company,
            Optional[records.Collaboration],
        ]
    ]: ...

    def joined_with_collaboration(
        self,
    ) -> QueryResult[Tuple[records.Plan, Optional[records.Collaboration]]]: ...

    def joined_with_provided_product_amount(
        self,
    ) -> QueryResult[Tuple[records.Plan, int]]: ...

    def delete(self) -> None: ...

    def update(self) -> PlanUpdate:
        """Prepare an update for all selected Plans."""


class PlanUpdate(DatabaseUpdate, Protocol):
    """Aggregate updates on a previously selected set of plan rows in
    the DB and execute them all in one.
    """

    def set_collaboration(self, collaboration: Optional[UUID]) -> Self:
        """Set the associated collaboration of all matching plans to the
        one specified via the collaboration argument. Specifying `None`
        will unset the collaboration field. The return value counts all
        plans that were updated through this method.
        """

    def set_requested_collaboration(self, collaboration: Optional[UUID]) -> Self:
        """Set the `requested_collaboration` field of all matching plans
        to the specified value.  A value `None` means that these plans
        are marked as not requesting membership in any
        collaboration. The return value counts all plans that were
        updated through this method.
        """


class PlanDraftResult(QueryResult[records.PlanDraft], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def planned_by(self, *company: UUID) -> Self: ...

    def update(self) -> PlanDraftUpdate: ...

    def joined_with_planner_and_email_address(
        self,
    ) -> QueryResult[
        tuple[records.PlanDraft, records.Company, records.EmailAddress]
    ]: ...

    def delete(self) -> int: ...


class PlanDraftUpdate(DatabaseUpdate, Protocol):
    def set_product_name(self, name: str) -> Self: ...

    def set_amount(self, n: int) -> Self: ...

    def set_description(self, description: str) -> Self: ...

    def set_labour_cost(self, costs: Decimal) -> Self: ...

    def set_means_cost(self, costs: Decimal) -> Self: ...

    def set_resource_cost(self, costs: Decimal) -> Self: ...

    def set_is_public_service(self, is_public_service: bool) -> Self: ...

    def set_timeframe(self, days: int) -> Self: ...

    def set_unit_of_distribution(self, unit: str) -> Self: ...


class PlanApprovalResult(QueryResult[records.PlanApproval], Protocol): ...


class CollaborationResult(QueryResult[records.Collaboration], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def with_name_ignoring_case(self, name: str) -> Self: ...

    def coordinated_by_company(self, company_id: UUID) -> Self: ...

    def of_plan(self, plan_id: UUID) -> Self: ...

    def joined_with_current_coordinator(
        self,
    ) -> QueryResult[Tuple[records.Collaboration, records.Company]]: ...


class CoordinationTenureResult(QueryResult[records.CoordinationTenure], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def of_collaboration(self, collaboration_id: UUID) -> Self: ...

    def joined_with_coordinator(
        self,
    ) -> QueryResult[Tuple[records.CoordinationTenure, records.Company]]: ...

    def ordered_by_start_date(self, *, ascending: bool = ...) -> Self: ...


class CoordinationTransferRequestResult(
    QueryResult[records.CoordinationTransferRequest], Protocol
):
    def with_id(self, id_: UUID) -> Self: ...

    def requested_by(self, coordination_tenure: UUID) -> Self: ...

    def joined_with_collaboration(
        self,
    ) -> QueryResult[
        Tuple[records.CoordinationTransferRequest, records.Collaboration]
    ]: ...


class MemberResult(QueryResult[records.Member], Protocol):
    def working_at_company(self, company: UUID) -> Self: ...

    def with_id(self, id_: UUID) -> Self: ...

    def with_email_address(self, email: str) -> Self: ...

    def joined_with_email_address(
        self,
    ) -> QueryResult[Tuple[records.Member, records.EmailAddress]]: ...

    def update(self) -> MemberUpdate: ...


class MemberUpdate(DatabaseUpdate, Protocol):
    def set_name(self, name: str) -> Self: ...


class PrivateConsumptionResult(QueryResult[records.PrivateConsumption], Protocol):
    def ordered_by_creation_date(self, *, ascending: bool = ...) -> Self: ...

    def with_id(self, id_: UUID) -> Self: ...

    def where_consumer_is_member(self, member: UUID) -> Self: ...

    def where_provider_is_company(self, company: UUID) -> Self: ...

    def joined_with_transfer_and_plan(
        self,
    ) -> QueryResult[
        Tuple[records.PrivateConsumption, records.Transfer, records.Plan]
    ]: ...

    def joined_with_transfer_and_plan_and_consumer(
        self,
    ) -> QueryResult[
        Tuple[
            records.PrivateConsumption,
            records.Transfer,
            records.Plan,
            records.Member,
        ]
    ]: ...


class PrivateConsumptionOfBasicServiceResult(
    QueryResult[records.PrivateConsumptionOfBasicService], Protocol
):
    def with_id(self, id_: UUID) -> Self: ...

    def where_consumer_is_member(self, member: UUID) -> Self: ...

    def joined_with_transfer(
        self,
    ) -> QueryResult[
        Tuple[records.PrivateConsumptionOfBasicService, records.Transfer]
    ]: ...

    def joined_with_transfer_and_basic_service(
        self,
    ) -> QueryResult[
        Tuple[
            records.PrivateConsumptionOfBasicService,
            records.Transfer,
            records.BasicService,
        ]
    ]: ...


class ProductiveConsumptionOfBasicServiceResult(
    QueryResult[records.ProductiveConsumptionOfBasicService], Protocol
):
    def with_id(self, id_: UUID) -> Self: ...

    def where_consumer_is_company(self, company: UUID) -> Self: ...

    def joined_with_transfer(
        self,
    ) -> QueryResult[
        Tuple[records.ProductiveConsumptionOfBasicService, records.Transfer]
    ]: ...

    def joined_with_transfer_and_basic_service(
        self,
    ) -> QueryResult[
        Tuple[
            records.ProductiveConsumptionOfBasicService,
            records.Transfer,
            records.BasicService,
        ]
    ]: ...


class ProductiveConsumptionResult(QueryResult[records.ProductiveConsumption], Protocol):
    def ordered_by_creation_date(self, *, ascending: bool = ...) -> Self: ...

    def with_id(self, id_: UUID) -> Self: ...

    def where_consumer_is_company(self, company: UUID) -> Self: ...

    def where_provider_is_company(self, company: UUID) -> Self: ...

    def joined_with_transfer_and_plan(
        self,
    ) -> QueryResult[
        Tuple[records.ProductiveConsumption, records.Transfer, records.Plan]
    ]: ...

    def joined_with_transfer_and_provider(
        self,
    ) -> QueryResult[
        Tuple[records.ProductiveConsumption, records.Transfer, records.Company]
    ]: ...

    def joined_with_transfer(
        self,
    ) -> QueryResult[Tuple[records.ProductiveConsumption, records.Transfer]]: ...

    def joined_with_transfer_and_plan_and_consumer(
        self,
    ) -> QueryResult[
        Tuple[
            records.ProductiveConsumption,
            records.Transfer,
            records.Plan,
            records.Company,
        ]
    ]: ...


class CompanyResult(QueryResult[records.Company], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def with_email_address(self, email: str) -> Self: ...

    def that_are_workplace_of_member(self, member: UUID) -> Self: ...

    def that_is_coordinating_collaboration(self, collaboration: UUID) -> Self: ...

    def add_worker(self, member: UUID) -> int: ...

    def remove_worker(self, member: UUID) -> int: ...

    def with_name_containing(self, query: str) -> Self: ...

    def with_email_containing(self, query: str) -> Self: ...

    def joined_with_email_address(
        self,
    ) -> QueryResult[Tuple[records.Company, records.EmailAddress]]: ...

    def update(self) -> CompanyUpdate: ...


class CompanyUpdate(DatabaseUpdate, Protocol):
    def set_name(self, name: str) -> Self: ...


class AccountantResult(QueryResult[records.Accountant], Protocol):
    def with_email_address(self, email: str) -> Self: ...

    def with_id(self, id_: UUID) -> Self: ...

    def joined_with_email_address(
        self,
    ) -> QueryResult[Tuple[records.Accountant, records.EmailAddress]]: ...

    def update(self) -> AccountantUpdate: ...


class AccountantUpdate(DatabaseUpdate, Protocol):
    def set_name(self, name: str) -> Self: ...


class TransferResult(QueryResult[records.Transfer], Protocol):
    def where_account_is_debtor(self, *account: UUID) -> Self: ...

    def where_account_is_creditor(self, *account: UUID) -> Self: ...

    def where_account_is_debtor_or_creditor(self, *account: UUID) -> Self: ...

    def joined_with_debtor(
        self,
    ) -> QueryResult[Tuple[records.Transfer, records.AccountOwner]]: ...

    def joined_with_creditor(
        self,
    ) -> QueryResult[Tuple[records.Transfer, records.AccountOwner]]: ...

    def joined_with_debtor_and_creditor(
        self,
    ) -> QueryResult[
        Tuple[records.Transfer, records.AccountOwner, records.AccountOwner]
    ]: ...

    def ordered_by_date(self, *, ascending: bool = ...) -> Self: ...


class AccountResult(QueryResult[records.Account], Protocol):
    def with_id(self, *id_: UUID) -> Self: ...

    def owned_by_member(self, *member: UUID) -> Self: ...

    def owned_by_company(self, *company: UUID) -> Self: ...

    def that_are_member_accounts(self) -> Self: ...

    def that_are_product_accounts(self) -> Self: ...

    def that_are_labour_accounts(self) -> Self: ...

    def joined_with_balance(self) -> QueryResult[Tuple[records.Account, Decimal]]: ...


class CompanyWorkInviteResult(QueryResult[records.CompanyWorkInvite], Protocol):
    def issued_by(self, company: UUID) -> Self: ...

    def addressing(self, member: UUID) -> Self: ...

    def with_id(self, id: UUID) -> Self: ...

    def delete(self) -> None: ...

    def joined_with_member(
        self,
    ) -> QueryResult[Tuple[records.CompanyWorkInvite, records.Member]]: ...


class EmailAddressResult(QueryResult[records.EmailAddress], Protocol):
    def with_address(self, *addresses: str) -> Self: ...

    def that_belong_to_member(self, member: UUID) -> Self: ...

    def that_belong_to_company(self, company: UUID) -> Self: ...

    def delete(self) -> None: ...

    def update(self) -> EmailAddressUpdate: ...


class EmailAddressUpdate(DatabaseUpdate, Protocol):
    def set_confirmation_timestamp(self, timestamp: Optional[datetime]) -> Self: ...


class AccountCredentialsResult(QueryResult[records.AccountCredentials], Protocol):
    def for_user_account_with_id(self, user_id: UUID) -> Self: ...

    def with_email_address(self, address: str) -> Self: ...

    def joined_with_accountant(
        self,
    ) -> QueryResult[
        Tuple[records.AccountCredentials, Optional[records.Accountant]]
    ]: ...

    def joined_with_email_address_and_accountant(
        self,
    ) -> QueryResult[
        Tuple[
            records.AccountCredentials,
            records.EmailAddress,
            Optional[records.Accountant],
        ]
    ]: ...

    def joined_with_member(
        self,
    ) -> QueryResult[Tuple[records.AccountCredentials, Optional[records.Member]]]: ...

    def joined_with_email_address_and_member(
        self,
    ) -> QueryResult[
        Tuple[
            records.AccountCredentials,
            records.EmailAddress,
            Optional[records.Member],
        ]
    ]: ...

    def joined_with_company(
        self,
    ) -> QueryResult[Tuple[records.AccountCredentials, Optional[records.Company]]]: ...

    def joined_with_email_address_and_company(
        self,
    ) -> QueryResult[
        Tuple[
            records.AccountCredentials,
            records.EmailAddress,
            Optional[records.Company],
        ]
    ]: ...

    def update(self) -> AccountCredentialsUpdate: ...


class AccountCredentialsUpdate(DatabaseUpdate, Protocol):
    def change_email_address(self, new_email_address: str) -> Self: ...

    def change_password_hash(self, new_password_hash: str) -> Self: ...


class PasswordResetRequestResult(QueryResult[records.PasswordResetRequest], Protocol):
    def with_email_address(self, email_address: str) -> Self: ...

    def with_creation_date_after(self, creation_threshold: datetime) -> Self: ...

    def delete(self) -> None: ...


class LanguageRepository(Protocol):
    def get_available_language_codes(self) -> Iterable[str]: ...


class RegisteredHoursWorkedResult(QueryResult[records.RegisteredHoursWorked], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def at_company(self, company: UUID) -> Self: ...

    def ordered_by_registration_time(self, *, is_ascending: bool = ...) -> Self: ...

    def joined_with_worker(self) -> QueryResult[
        Tuple[
            records.RegisteredHoursWorked,
            records.Member,
        ]
    ]: ...

    def joined_with_transfer_of_work_certificates(self) -> QueryResult[
        Tuple[
            records.RegisteredHoursWorked,
            records.Transfer,
        ]
    ]: ...

    def joined_with_worker_and_transfer_of_work_certificates(self) -> QueryResult[
        Tuple[
            records.RegisteredHoursWorked,
            records.Member,
            records.Transfer,
        ]
    ]: ...


class BasicServiceResult(QueryResult[records.BasicService], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def of_provider(self, member: UUID) -> Self: ...

    def that_are_active(self) -> Self: ...

    def with_name_containing(self, query: str) -> Self: ...

    def with_id_containing(self, query: str) -> Self: ...

    def ordered_by_creation_date(self, *, ascending: bool = ...) -> Self: ...

    def ordered_by_provider_name(self, *, ascending: bool = ...) -> Self: ...

    def joined_with_provider(
        self,
    ) -> QueryResult[Tuple[records.BasicService, records.Member]]: ...

    def update(self) -> BasicServiceUpdate: ...


class BasicServiceUpdate(DatabaseUpdate, Protocol):
    def set_deactivated_on(self, deactivated_on: datetime) -> Self: ...


class EmailResult(QueryResult[records.Email], Protocol):
    def with_id(self, id_: UUID) -> Self: ...

    def that_have_not_been_sent(self) -> Self: ...

    def ordered_by_retry_count_and_creation_date(self) -> Self: ...

    def update(self) -> EmailUpdate: ...


class EmailUpdate(DatabaseUpdate, Protocol):
    def set_sent_at(self, sent_at: datetime) -> Self: ...

    def set_last_error(self, message: str) -> Self: ...

    def increment_retry_count(self) -> Self: ...


class DatabaseGateway(Protocol):
    def create_private_consumption(
        self,
        id: UUID,
        transfer_of_private_consumption: UUID,
        transfer_of_compensation: UUID | None,
        amount: int,
        plan: UUID,
    ) -> records.PrivateConsumption: ...

    def get_private_consumptions(self) -> PrivateConsumptionResult: ...

    def create_private_consumption_of_basic_service(
        self,
        id: UUID,
        basic_service: UUID,
        transfer_of_consumption: UUID,
        transfer_of_taxes: UUID,
    ) -> records.PrivateConsumptionOfBasicService: ...

    def get_private_consumptions_of_basic_service(
        self,
    ) -> PrivateConsumptionOfBasicServiceResult: ...

    def create_productive_consumption(
        self,
        id: UUID,
        plan: UUID,
        amount: int,
        transfer_of_productive_consumption: UUID,
        transfer_of_compensation: UUID | None,
    ) -> records.ProductiveConsumption: ...

    def get_productive_consumptions(self) -> ProductiveConsumptionResult: ...

    def create_productive_consumption_of_basic_service(
        self,
        id: UUID,
        basic_service: UUID,
        transfer_of_consumption: UUID,
        transfer_of_taxes: UUID,
    ) -> records.ProductiveConsumptionOfBasicService: ...

    def get_productive_consumptions_of_basic_service(
        self,
    ) -> ProductiveConsumptionOfBasicServiceResult: ...

    def create_plan(
        self,
        creation_timestamp: datetime,
        planner: UUID,
        production_costs: records.ProductionCosts,
        product_name: str,
        distribution_unit: str,
        amount_produced: int,
        product_description: str,
        duration_in_days: int,
        is_public_service: bool,
    ) -> records.Plan: ...

    def get_plans(self) -> PlanResult: ...

    def create_collaboration(
        self,
        creation_timestamp: datetime,
        name: str,
        description: str,
        account: UUID,
    ) -> records.Collaboration: ...

    def get_collaborations(self) -> CollaborationResult: ...

    def create_coordination_tenure(
        self, company: UUID, collaboration: UUID, start_date: datetime
    ) -> records.CoordinationTenure: ...

    def get_coordination_tenures(self) -> CoordinationTenureResult: ...

    def create_coordination_transfer_request(
        self,
        requesting_coordination_tenure: UUID,
        candidate: UUID,
        request_date: datetime,
    ) -> records.CoordinationTransferRequest: ...

    def get_coordination_transfer_requests(
        self,
    ) -> CoordinationTransferRequestResult: ...

    def create_transfer(
        self,
        date: datetime,
        debit_account: UUID,
        credit_account: UUID,
        value: Decimal,
        type: TransferType,
    ) -> records.Transfer: ...

    def get_transfers(self) -> TransferResult: ...

    def create_company_work_invite(
        self, company: UUID, member: UUID
    ) -> records.CompanyWorkInvite: ...

    def get_company_work_invites(self) -> CompanyWorkInviteResult: ...

    def create_member(
        self,
        *,
        account_credentials: UUID,
        name: str,
        account: records.Account,
        registered_on: datetime,
    ) -> records.Member: ...

    def get_members(self) -> MemberResult: ...

    def create_company(
        self,
        account_credentials: UUID,
        name: str,
        means_account: records.Account,
        labour_account: records.Account,
        resource_account: records.Account,
        products_account: records.Account,
        registered_on: datetime,
    ) -> records.Company: ...

    def get_companies(self) -> CompanyResult: ...

    def create_accountant(
        self, account_credentials: UUID, name: str
    ) -> records.Accountant: ...

    def get_accountants(self) -> AccountantResult: ...

    def create_email_address(
        self, *, address: str, confirmed_on: Optional[datetime]
    ) -> records.EmailAddress: ...

    def get_email_addresses(self) -> EmailAddressResult: ...

    def create_plan_draft(
        self,
        planner: UUID,
        product_name: str,
        description: str,
        costs: records.ProductionCosts,
        production_unit: str,
        amount: int,
        timeframe_in_days: int,
        is_public_service: bool,
        creation_timestamp: datetime,
    ) -> records.PlanDraft: ...

    def get_plan_drafts(self) -> PlanDraftResult: ...

    def create_account(self) -> records.Account: ...

    def get_accounts(self) -> AccountResult: ...

    def create_account_credentials(
        self, email_address: str, password_hash: str
    ) -> records.AccountCredentials: ...

    def get_account_credentials(self) -> AccountCredentialsResult: ...

    def get_password_reset_requests(self) -> PasswordResetRequestResult: ...

    def create_password_reset_request(
        self, email_address: str, reset_token: str, created_at: datetime
    ) -> records.PasswordResetRequest: ...

    def create_registered_hours_worked(
        self,
        id: UUID,
        company: UUID,
        member: UUID,
        transfer_of_work_certificates: UUID,
        transfer_of_taxes: UUID,
        registered_on: datetime,
    ) -> records.RegisteredHoursWorked: ...

    def get_registered_hours_worked(self) -> RegisteredHoursWorkedResult: ...

    def create_plan_approval(
        self,
        plan_id: UUID,
        date: datetime,
        transfer_of_credit_p: UUID,
        transfer_of_credit_r: UUID,
        transfer_of_credit_a: UUID,
    ) -> records.PlanApproval: ...

    def get_plan_approvals(self) -> PlanApprovalResult: ...

    def create_plan_rejection(
        self,
        plan_id: UUID,
        date: datetime,
    ) -> records.PlanRejection: ...

    def create_basic_service(
        self,
        name: str,
        description: str,
        provider: UUID,
        created_on: datetime,
    ) -> records.BasicService: ...

    def get_basic_services(self) -> BasicServiceResult: ...

    def create_email(
        self, created_at: datetime, recipient: str, sender: str, subject: str, html: str
    ) -> records.Email: ...

    def get_emails(self) -> EmailResult: ...
