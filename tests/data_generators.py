"""Data generators defined in this module *should* only interact with
interactor objects.  Some of the classes in this module violate this
rule though. Feel free to change them so that they comply.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Iterable, List, Optional, Union
from uuid import UUID, uuid4

from tests.datetime_service import FakeDatetimeService
from workers_control.core import records
from workers_control.core.interactors import (
    confirm_member,
    get_collab_summary,
    register_productive_consumption_of_basic_service,
)
from workers_control.core.interactors.accept_collaboration import (
    AcceptCollaborationInteractor,
    AcceptCollaborationRequest,
)
from workers_control.core.interactors.answer_company_work_invite import (
    AnswerCompanyWorkInviteInteractor,
    AnswerCompanyWorkInviteRequest,
)
from workers_control.core.interactors.approve_plan import ApprovePlanInteractor
from workers_control.core.interactors.confirm_company import ConfirmCompanyInteractor
from workers_control.core.interactors.create_basic_service import (
    CreateBasicServiceInteractor,
    CreateBasicServiceRequest,
)
from workers_control.core.interactors.create_collaboration import (
    CreateCollaborationInteractor,
    CreateCollaborationRequest,
)
from workers_control.core.interactors.create_plan_draft import CreatePlanDraft, Request
from workers_control.core.interactors.deactivate_basic_service import (
    DeactivateBasicServiceInteractor,
)
from workers_control.core.interactors.deactivate_basic_service import (
    Request as DeactivateBasicServiceRequest,
)
from workers_control.core.interactors.file_plan_with_accounting import (
    FilePlanWithAccounting,
)
from workers_control.core.interactors.invite_worker_to_company import (
    InviteWorkerToCompanyInteractor,
)
from workers_control.core.interactors.register_accountant import (
    RegisterAccountantInteractor,
)
from workers_control.core.interactors.register_company import RegisterCompany
from workers_control.core.interactors.register_hours_worked import (
    RegisterHoursWorkedInteractor,
    RegisterHoursWorkedRequest,
)
from workers_control.core.interactors.register_member import RegisterMemberInteractor
from workers_control.core.interactors.register_private_consumption import (
    RegisterPrivateConsumption,
    RegisterPrivateConsumptionRequest,
    RegisterPrivateConsumptionResponse,
)
from workers_control.core.interactors.register_private_consumption_of_basic_service import (
    RegisterPrivateConsumptionOfBasicServiceInteractor,
    RegisterPrivateConsumptionOfBasicServiceRequest,
    RegisterPrivateConsumptionOfBasicServiceResponse,
)
from workers_control.core.interactors.register_productive_consumption import (
    RegisterProductiveConsumptionInteractor,
    RegisterProductiveConsumptionRequest,
    RegisterProductiveConsumptionResponse,
)
from workers_control.core.interactors.reject_plan import RejectPlanInteractor
from workers_control.core.interactors.request_collaboration import (
    RequestCollaborationInteractor,
    RequestCollaborationRequest,
)
from workers_control.core.interactors.request_coordination_transfer import (
    RequestCoordinationTransferInteractor,
)
from workers_control.core.interactors.send_accountant_registration_token import (
    SendAccountantRegistrationTokenInteractor,
)
from workers_control.core.password_hasher import PasswordHasher
from workers_control.core.repositories import DatabaseGateway
from workers_control.core.transfers import TransferType


@dataclass
class MemberGenerator:
    email_generator: EmailGenerator
    register_member_interactor: RegisterMemberInteractor
    confirm_member_interactor: confirm_member.ConfirmMemberInteractor

    def create_member(
        self,
        *,
        email: Optional[str] = None,
        name: str = "test member name",
        password: str = "password",
        confirmed: bool = True,
    ) -> UUID:
        if email is None:
            email = self.email_generator.get_random_email()
        register_response = self.register_member_interactor.register_member(
            request=RegisterMemberInteractor.Request(
                email=email, name=name, password=password
            )
        )
        assert register_response.user_id
        if confirmed:
            confirm_response = self.confirm_member_interactor.confirm_member(
                confirm_member.ConfirmMemberInteractor.Request(
                    email_address=email,
                )
            )
            assert confirm_response.is_confirmed
        return register_response.user_id


@dataclass
class CompanyGenerator:
    email_generator: EmailGenerator
    datetime_service: FakeDatetimeService
    worker_affiliation_generator: WorkerAffiliationGenerator
    register_company_interactor: RegisterCompany
    confirm_company_interactor: ConfirmCompanyInteractor
    password_hasher: PasswordHasher
    database: DatabaseGateway

    def create_company_record(
        self,
        *,
        email: Optional[str] = None,
        name: str = "Company Name",
        password: str = "password",
        workers: Optional[Iterable[UUID]] = None,
    ) -> records.Company:
        company_id = self.create_company(
            email=email, confirmed=True, name=name, workers=workers, password=password
        )
        company = self.database.get_companies().with_id(company_id).first()
        assert company
        return company

    def create_company(
        self,
        *,
        name: str = "test company",
        confirmed: bool = True,
        email: Optional[str] = None,
        password: Optional[str] = None,
        workers: Optional[Iterable[UUID]] = None,
    ) -> UUID:
        if email is None:
            email = self.email_generator.get_random_email()
        if password is None:
            password = "test password"
        response = self.register_company_interactor.register_company(
            request=RegisterCompany.Request(
                name=name,
                email=email,
                password=password,
            )
        )
        company = response.company_id
        assert company
        if workers:
            self.worker_affiliation_generator.add_workers_to_company(company, workers)
        if not confirmed:
            return company
        confirm_response = self.confirm_company_interactor.confirm_company(
            request=ConfirmCompanyInteractor.Request(email_address=email)
        )
        assert confirm_response.is_confirmed
        return company


class EmailGenerator:
    def get_random_email(self) -> str:
        return str(uuid4()) + "@cp.org"


@dataclass
class PlanGenerator:
    company_generator: CompanyGenerator
    database_gateway: DatabaseGateway
    request_collaboration: RequestCollaborationInteractor
    accept_collaboration: AcceptCollaborationInteractor
    create_plan_draft_interactor: CreatePlanDraft
    file_plan_with_accounting: FilePlanWithAccounting
    approve_plan_interactor: ApprovePlanInteractor
    get_collab_summary_interactor: get_collab_summary.GetCollabSummaryInteractor
    reject_plan_interactor: RejectPlanInteractor

    def create_plan(
        self,
        *,
        amount: int = 100,
        approved: bool = True,
        costs: Optional[records.ProductionCosts] = None,
        description: str = "Beschreibung für Produkt A.",
        is_public_service: bool = False,
        planner: Optional[UUID] = None,
        product_name: str = "Produkt A",
        production_unit: str = "500 Gramm",
        timeframe: Optional[int] = None,
        requested_collaboration: Optional[UUID] = None,
        collaboration: Optional[UUID] = None,
        rejected: bool = False,
    ) -> UUID:
        assert not (
            requested_collaboration and collaboration
        ), "You cannot request a new collaboration for a plan that already belongs to one."
        if planner is None:
            planner = self.company_generator.create_company()
        draft = self.draft_plan(
            planner=planner,
            costs=costs,
            product_name=product_name,
            production_unit=production_unit,
            amount=amount,
            description=description,
            timeframe=timeframe,
            is_public_service=is_public_service,
        )
        file_plan_response = self.file_plan_with_accounting.file_plan_with_accounting(
            request=FilePlanWithAccounting.Request(
                draft_id=draft, filing_company=planner
            )
        )
        assert file_plan_response.plan_id
        assert file_plan_response.is_plan_successfully_filed
        assert not (approved and rejected)
        if not approved and not rejected:
            return file_plan_response.plan_id
        if approved:
            response = self.approve_plan_interactor.approve_plan(
                ApprovePlanInteractor.Request(plan=file_plan_response.plan_id)
            )
            assert response.is_plan_approved
        if rejected:
            rejected_response = self.reject_plan_interactor.reject_plan(
                RejectPlanInteractor.Request(plan=file_plan_response.plan_id)
            )
            assert rejected_response.is_plan_rejected
        if requested_collaboration:
            self._request_collaboration(
                planner=planner,
                plan=file_plan_response.plan_id,
                collaboration=requested_collaboration,
            )
        if collaboration:
            self._add_plan_to_collaboration(
                planner=planner,
                plan_id=file_plan_response.plan_id,
                collaboration=collaboration,
            )
        return file_plan_response.plan_id

    def _add_plan_to_collaboration(
        self,
        planner: UUID,
        plan_id: UUID,
        collaboration: UUID,
    ) -> None:
        self._request_collaboration(
            planner=planner,
            plan=plan_id,
            collaboration=collaboration,
        )
        coordinator = self._get_collaboration_coordinator(collaboration, planner)
        self._accept_collaboration(
            coordinator=coordinator,
            plan=plan_id,
            collaboration=collaboration,
        )

    def _request_collaboration(
        self,
        planner: UUID,
        plan: UUID,
        collaboration: UUID,
    ) -> None:
        request = RequestCollaborationRequest(
            requester_id=planner, plan_id=plan, collaboration_id=collaboration
        )
        response = self.request_collaboration.execute(request)
        if response.is_rejected:
            assert response.rejection_reason
            raise RuntimeError(response.rejection_reason)

    def _accept_collaboration(
        self,
        coordinator: UUID,
        plan: UUID,
        collaboration: UUID,
    ) -> None:
        request = AcceptCollaborationRequest(
            requester_id=coordinator, plan_id=plan, collaboration_id=collaboration
        )
        response = self.accept_collaboration.execute(request)
        if response.is_rejected:
            assert response.rejection_reason
            raise RuntimeError(response.rejection_reason)

    def _get_collaboration_coordinator(
        self, collaboration: UUID, planner: UUID
    ) -> UUID:
        request = get_collab_summary.GetCollabSummaryRequest(
            requester_id=planner, collab_id=collaboration
        )
        response = self.get_collab_summary_interactor.execute(request)
        assert response
        return response.current_coordinator

    def draft_plan(
        self,
        planner: Optional[UUID] = None,
        timeframe: Optional[int] = None,
        costs: Optional[records.ProductionCosts] = None,
        is_public_service: Optional[bool] = None,
        product_name: Optional[str] = None,
        description: Optional[str] = None,
        production_unit: Optional[str] = None,
        amount: Optional[int] = None,
    ) -> UUID:
        if amount is None:
            amount = 5
        if production_unit is None:
            production_unit = "test unit"
        if description is None:
            description = "Beschreibung für Produkt A."
        if is_public_service is None:
            is_public_service = False
        if product_name is None:
            product_name = "Produkt A."
        if costs is None:
            costs = records.ProductionCosts(Decimal(1), Decimal(1), Decimal(1))
        if planner is None:
            planner = self.company_generator.create_company()
        if timeframe is None:
            timeframe = 14
        response = self.create_plan_draft_interactor.create_draft(
            request=Request(
                costs=costs,
                product_name=product_name,
                production_unit=production_unit,
                production_amount=amount,
                description=description,
                timeframe_in_days=timeframe,
                is_public_service=is_public_service,
                planner=planner,
            )
        )
        assert not response.is_rejected, f"Could not create draft: {response}"
        assert response.draft_id
        return response.draft_id


@dataclass
class ConsumptionGenerator:
    plan_generator: PlanGenerator
    company_generator: CompanyGenerator
    member_generator: MemberGenerator
    register_productive_consumption: RegisterProductiveConsumptionInteractor
    register_private_consumption_interactor: RegisterPrivateConsumption
    basic_service_generator: BasicServiceGenerator
    register_basic_service_interactor: (
        RegisterPrivateConsumptionOfBasicServiceInteractor
    )
    register_productive_basic_service_interactor: (
        register_productive_consumption_of_basic_service.RegisterProductiveConsumptionOfBasicServiceInteractor
    )

    def create_resource_consumption_by_company(
        self,
        *,
        consumer: Optional[UUID] = None,
        plan: Optional[UUID] = None,
        amount: int = 1,
        consumption_id: Optional[UUID] = None,
    ) -> RegisterProductiveConsumptionResponse:
        return self._create_productive_consumption(
            consumption_type=records.ConsumptionType.raw_materials,
            consumer=consumer,
            plan=plan,
            amount=amount,
            consumption_id=consumption_id,
        )

    def create_fixed_means_consumption(
        self,
        *,
        consumer: Optional[UUID] = None,
        plan: Optional[UUID] = None,
        amount: int = 1,
        consumption_id: Optional[UUID] = None,
    ) -> RegisterProductiveConsumptionResponse:
        return self._create_productive_consumption(
            consumption_type=records.ConsumptionType.means_of_prod,
            consumer=consumer,
            plan=plan,
            amount=amount,
            consumption_id=consumption_id,
        )

    def _create_productive_consumption(
        self,
        *,
        consumption_type: records.ConsumptionType,
        consumer: Optional[UUID] = None,
        plan: Optional[UUID] = None,
        amount: int = 1,
        consumption_id: Optional[UUID] = None,
    ) -> RegisterProductiveConsumptionResponse:
        if consumer is None:
            consumer = self.company_generator.create_company()
        if plan is None:
            plan = self.plan_generator.create_plan()
        request = RegisterProductiveConsumptionRequest(
            consumer=consumer,
            plan=plan,
            amount=amount,
            consumption_type=consumption_type,
            consumption_id=consumption_id or uuid4(),
        )
        response = self.register_productive_consumption.execute(request)
        if response.is_rejected:
            assert response.rejection_reason
            raise RuntimeError(response.rejection_reason)
        return response

    def create_private_consumption(
        self,
        consumer: Optional[UUID] = None,
        amount: int = 1,
        plan: Optional[UUID] = None,
        consumption_id: Optional[UUID] = None,
    ) -> RegisterPrivateConsumptionResponse:
        if consumer is None:
            consumer = self.member_generator.create_member()
        if plan is None:
            plan = self.plan_generator.create_plan()
        request = RegisterPrivateConsumptionRequest(
            amount=amount,
            plan=plan,
            consumer=consumer,
            consumption_id=consumption_id or uuid4(),
        )
        response = (
            self.register_private_consumption_interactor.register_private_consumption(
                request
            )
        )
        if not response.is_accepted:
            assert response.rejection_reason
            raise RuntimeError(response.rejection_reason)
        return response

    def create_private_consumption_of_basic_service(
        self,
        consumer: Optional[UUID] = None,
        amount: Decimal = Decimal(1),
        basic_service: Optional[UUID] = None,
        consumption_id: Optional[UUID] = None,
    ) -> RegisterPrivateConsumptionOfBasicServiceResponse:
        if consumer is None:
            consumer = self.member_generator.create_member()
        if basic_service is None:
            basic_service = self.basic_service_generator.create_basic_service()
        request = RegisterPrivateConsumptionOfBasicServiceRequest(
            amount=amount,
            basic_service=basic_service,
            consumer=consumer,
            consumption_id=consumption_id or uuid4(),
        )
        response = self.register_basic_service_interactor.execute(request)
        if not response.is_accepted:
            assert response.rejection_reason
            raise RuntimeError(response.rejection_reason)
        return response

    def create_productive_consumption_of_basic_service(
        self,
        consumer: Optional[UUID] = None,
        amount: Decimal = Decimal(1),
        basic_service: Optional[UUID] = None,
        consumption_id: Optional[UUID] = None,
    ) -> register_productive_consumption_of_basic_service.Response:
        if consumer is None:
            consumer = self.company_generator.create_company()
        if basic_service is None:
            basic_service = self.basic_service_generator.create_basic_service()
        request = register_productive_consumption_of_basic_service.Request(
            amount=amount,
            basic_service=basic_service,
            consumer=consumer,
            consumption_id=consumption_id or uuid4(),
        )
        response = self.register_productive_basic_service_interactor.execute(request)
        if not response.is_accepted:
            assert response.rejection_reason
            raise RuntimeError(response.rejection_reason)
        return response


@dataclass
class TransferGenerator:
    datetime_service: FakeDatetimeService
    database_gateway: DatabaseGateway
    company_generator: CompanyGenerator

    def create_transfer(
        self,
        date: Optional[datetime] = None,
        debit_account: Optional[UUID] = None,
        credit_account: Optional[UUID] = None,
        value: Optional[Decimal] = None,
        type: Optional[TransferType] = None,
    ) -> records.Transfer:
        if date is None:
            date = self.datetime_service.now()
        if debit_account is None:
            company = self.company_generator.create_company_record()
            debit_account = company.means_account
        if credit_account is None:
            company = self.company_generator.create_company_record()
            credit_account = company.product_account
        if value is None:
            value = Decimal(10)
        if type is None:
            type = TransferType.credit_p
        return self.database_gateway.create_transfer(
            date=date,
            debit_account=debit_account,
            credit_account=credit_account,
            value=value,
            type=type,
        )


@dataclass
class CollaborationGenerator:
    datetime_service: FakeDatetimeService
    company_generator: CompanyGenerator
    database_gateway: DatabaseGateway
    create_collaboration_interactor: CreateCollaborationInteractor
    request_collaboration_interactor: RequestCollaborationInteractor
    accept_collaboration_interactor: AcceptCollaborationInteractor

    def create_collaboration(
        self,
        name: Optional[str] = None,
        coordinator: Optional[Union[records.Company, UUID]] = None,
        plans: Optional[List[UUID]] = None,
    ) -> UUID:
        if name is None:
            name = f"name_{uuid4()}"
        if coordinator is None:
            coordinator = self.company_generator.create_company_record()
        if isinstance(coordinator, records.Company):
            coordinator = coordinator.id
        uc_request = CreateCollaborationRequest(
            coordinator_id=coordinator, name=name, description="test info"
        )
        uc_response = self.create_collaboration_interactor.execute(uc_request)
        assert not uc_response.is_rejected
        collaboration_id = uc_response.collaboration_id
        assert collaboration_id
        if plans is not None:
            for plan in plans:
                planner = self._get_planner(plan)
                self._add_plan_to_collaboration(
                    planner=planner,
                    plan=plan,
                    collaboration=collaboration_id,
                    coordinator=coordinator,
                )
        collaboration_record = (
            self.database_gateway.get_collaborations().with_id(collaboration_id).first()
        )
        assert collaboration_record
        return collaboration_record.id

    def _get_planner(self, plan: UUID) -> UUID:
        plan_record = self.database_gateway.get_plans().with_id(plan).first()
        assert plan_record
        return plan_record.planner

    def _add_plan_to_collaboration(
        self,
        planner: UUID,
        plan: UUID,
        collaboration: UUID,
        coordinator: UUID,
    ) -> None:
        request = RequestCollaborationRequest(
            requester_id=planner, plan_id=plan, collaboration_id=collaboration
        )
        request_response = self.request_collaboration_interactor.execute(request)
        if request_response.is_rejected:
            assert request_response.rejection_reason
            raise RuntimeError(request_response.rejection_reason)
        accept_response = self.accept_collaboration_interactor.execute(
            AcceptCollaborationRequest(coordinator, plan, collaboration)
        )
        if accept_response.is_rejected:
            assert accept_response.rejection_reason
            raise RuntimeError(accept_response.rejection_reason)


@dataclass
class CoordinationTenureGenerator:
    datetime_service: FakeDatetimeService
    company_generator: CompanyGenerator
    database_gateway: DatabaseGateway
    create_collaboration_interactor: CreateCollaborationInteractor

    def create_coordination_tenure(
        self, collaboration: Optional[UUID] = None, coordinator: Optional[UUID] = None
    ) -> UUID:
        if coordinator is None:
            coordinator = self.company_generator.create_company()
        if collaboration is None:
            collaboration = self._create_collab(coordinator=coordinator)
        tenure = self._create_tenure(
            collaboration=collaboration, coordinator=coordinator
        )
        return tenure

    def _create_collab(self, coordinator: UUID) -> UUID:
        uc_request = CreateCollaborationRequest(
            coordinator_id=coordinator, name=f"name_{uuid4()}", description="test info"
        )
        uc_response = self.create_collaboration_interactor.execute(uc_request)
        assert uc_response.collaboration_id
        collaboration = (
            self.database_gateway.get_collaborations()
            .with_id(uc_response.collaboration_id)
            .first()
        )
        assert collaboration
        return collaboration.id

    def _create_tenure(self, collaboration: UUID, coordinator: UUID) -> UUID:
        tenure = self.database_gateway.create_coordination_tenure(
            company=coordinator,
            collaboration=collaboration,
            start_date=self.datetime_service.now(),
        )
        return tenure.id


@dataclass
class CoordinationTransferRequestGenerator:
    collaboration_generator: CollaborationGenerator
    company_generator: CompanyGenerator
    request_transfer_interactor: RequestCoordinationTransferInteractor

    def create_coordination_transfer_request(
        self,
        requester: Optional[UUID] = None,
        collaboration: Optional[UUID] = None,
        candidate: Optional[UUID] = None,
    ) -> UUID:
        if requester is None:
            requester = self.company_generator.create_company()
        if collaboration is None:
            collaboration = self.collaboration_generator.create_collaboration()
        if candidate is None:
            candidate = self.company_generator.create_company()
        request_response = self.request_transfer_interactor.request_transfer(
            RequestCoordinationTransferInteractor.Request(
                requester=requester,
                collaboration=collaboration,
                candidate=candidate,
            )
        )
        assert not request_response.is_rejected, request_response.rejection_reason
        assert request_response.transfer_request
        transfer_request = request_response.transfer_request
        return transfer_request


@dataclass
class AccountantGenerator:
    invite_accountant_interactor: SendAccountantRegistrationTokenInteractor
    register_accountant_interactor: RegisterAccountantInteractor
    email_generator: EmailGenerator

    def create_accountant(
        self,
        *,
        email_address: Optional[str] = None,
        name: Optional[str] = None,
        password: Optional[str] = None,
    ) -> UUID:
        if email_address is None:
            email_address = self.email_generator.get_random_email()
        if name is None:
            name = "user name test"
        if password is None:
            password = "password123"
        send_response = (
            self.invite_accountant_interactor.send_accountant_registration_token(
                request=SendAccountantRegistrationTokenInteractor.Request(
                    email=email_address
                )
            )
        )
        assert send_response.is_success, "Invitation token could not be sent."
        response = self.register_accountant_interactor.register_accountant(
            request=RegisterAccountantInteractor.Request(
                name=name,
                email=email_address,
                password=password,
            )
        )
        assert response.is_accepted
        assert response.user_id
        return response.user_id


@dataclass
class WorkerAffiliationGenerator:
    invite_worker_interactor: InviteWorkerToCompanyInteractor
    answer_invite_interactor: AnswerCompanyWorkInviteInteractor

    def add_workers_to_company(self, company: UUID, workers: Iterable[UUID]) -> None:
        for worker in workers:
            self._add_worker_to_company(company, worker)

    def _add_worker_to_company(self, company: UUID, worker: UUID) -> None:
        response = self.invite_worker_interactor.invite_worker(
            InviteWorkerToCompanyInteractor.Request(company=company, worker=worker)
        )
        if response.rejection_reason:
            raise ValueError(
                f"Could not invite worker {worker} to company {company}: {response.rejection_reason}"
            )
        if response.invite_id:
            answer_response = self.answer_invite_interactor.execute(
                AnswerCompanyWorkInviteRequest(
                    is_accepted=True,
                    invite_id=response.invite_id,
                    user=worker,
                )
            )
            if answer_response.failure_reason:
                raise ValueError(
                    f"Could not accept invite for worker {worker}: {answer_response.failure_reason}"
                )


@dataclass
class RegisteredHoursWorkedGenerator:
    interactor: RegisterHoursWorkedInteractor

    def register_hours_worked(
        self,
        company: UUID,
        worker: UUID,
        hours: Decimal,
        registered_hours_worked_id: UUID | None = None,
    ) -> None:
        request = RegisterHoursWorkedRequest(
            company_id=company,
            worker_id=worker,
            hours_worked=hours,
            registered_hours_worked_id=registered_hours_worked_id or uuid4(),
        )
        response = self.interactor.execute(request)
        assert not response.is_rejected


@dataclass
class BasicServiceGenerator:
    interactor: CreateBasicServiceInteractor
    deactivate_basic_service_interactor: DeactivateBasicServiceInteractor
    member_generator: MemberGenerator

    def create_basic_service(
        self,
        *,
        member: UUID | None = None,
        name: str = "Default Basic Service",
        description: str = "Default description",
        deactivated: bool = False,
    ) -> UUID:
        if member is None:
            member = self.member_generator.create_member()
        request = CreateBasicServiceRequest(
            member_id=member,
            name=name,
            description=description,
        )
        response = self.interactor.execute(request)
        assert not response.is_rejected
        assert response.basic_service_id is not None
        if deactivated:
            deactivation_response = self.deactivate_basic_service_interactor.execute(
                DeactivateBasicServiceRequest(basic_service=response.basic_service_id)
            )
            assert not deactivation_response.is_rejected
        return response.basic_service_id
