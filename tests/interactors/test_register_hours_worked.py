from decimal import Decimal
from uuid import UUID, uuid4

from parameterized import parameterized

from workers_control.core.interactors.register_hours_worked import (
    RegisterHoursWorkedInteractor,
    RegisterHoursWorkedRequest,
    RegisterHoursWorkedResponse,
)
from workers_control.core.records import ProductionCosts
from workers_control.core.services.payout_factor import PayoutFactorService

from ..base_test_case import BaseTestCase


class RegisterHoursWorkedTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.register_hours_worked = self.injector.get(RegisterHoursWorkedInteractor)
        self.fic_service = self.injector.get(PayoutFactorService)

    def test_that_request_is_rejected_if_worker_is_not_member_of_company(
        self,
    ) -> None:
        worker1 = self.member_generator.create_member()
        worker2 = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker1])
        response = self.register_hours_worked.execute(
            self.make_request(company.id, worker2, hours_worked=Decimal(50))
        )
        assert response.is_rejected
        assert (
            response.rejection_reason
            == RegisterHoursWorkedResponse.RejectionReason.worker_not_at_company
        )
        assert not response.registered_hours_worked_id

    def test_that_request_is_granted_when_worker_is_member_of_company(self) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        amount_to_transfer = Decimal(50)
        response = self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=amount_to_transfer)
        )
        assert not response.is_rejected
        assert response.registered_hours_worked_id

    def test_that_request_with_negative_hours_worked_is_rejected(self) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        response = self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=Decimal("-1"))
        )
        assert response.is_rejected

    def test_that_request_with_zero_hours_worked_is_rejected(self) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        response = self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=Decimal("0"))
        )
        assert response.is_rejected

    def test_that_request_with_zero_hours_worked_is_rejected_for_the_right_reason(
        self,
    ) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        response = self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=Decimal("0"))
        )
        assert (
            response.rejection_reason
            == RegisterHoursWorkedResponse.RejectionReason.hours_worked_must_be_positive
        )
        assert not response.registered_hours_worked_id

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_with_no_plans_at_all_worker_receives_all_hours_worked_as_certificates(
        self,
        hours_worked: Decimal,
    ) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        self.assertAlmostEqual(
            self.balance_checker.get_member_account_balance(worker), hours_worked
        )

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_with_no_plans_at_all_company_gets_deducted_all_hours_worked(
        self,
        hours_worked: Decimal,
    ) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        assert (
            self.balance_checker.get_company_account_balances(company.id).a_account
            == -hours_worked
        )

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_that_with_all_productive_plans_worker_receives_all_hours_worked_as_certificates(
        self,
        hours_worked: Decimal,
    ) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self.plan_generator.create_plan(
            is_public_service=False,
            costs=ProductionCosts(
                labour_cost=Decimal(10),
                means_cost=Decimal(10),
                resource_cost=Decimal(10),
            ),
        )
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        self.assertAlmostEqual(
            self.balance_checker.get_member_account_balance(worker), hours_worked
        )

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_that_with_all_productive_plans_company_gets_deducted_all_hours_worked(
        self,
        hours_worked: Decimal,
    ) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self.plan_generator.create_plan(
            is_public_service=False,
            costs=ProductionCosts(
                labour_cost=Decimal(10),
                means_cost=Decimal(10),
                resource_cost=Decimal(10),
            ),
        )
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        assert (
            self.balance_checker.get_company_account_balances(company.id).a_account
            == -hours_worked
        )

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_that_with_fic_of_one_half_worker_receives_half_of_hours_worked_as_certificates(
        self,
        hours_worked: Decimal,
    ) -> None:
        self.economic_scenarios.setup_environment_with_fic(Decimal(0.5))
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        self.assertAlmostEqual(
            self.balance_checker.get_member_account_balance(worker), hours_worked / 2
        )

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_that_with_fic_of_one_half_company_gets_deducted_half_of_hours_worked(
        self,
        hours_worked: Decimal,
    ) -> None:
        self.economic_scenarios.setup_environment_with_fic(Decimal(0.5))
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        assert (
            self.balance_checker.get_company_account_balances(company.id).a_account
            == -hours_worked
        )

    def test_that_with_fic_of_zero_worker_receives_zero_certificates(self) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self._make_fic_zero()
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=Decimal(10))
        )
        assert self.balance_checker.get_member_account_balance(worker) == Decimal("0")

    @parameterized.expand(
        [
            (Decimal(5.3),),
            (Decimal(20),),
        ]
    )
    def test_that_with_fic_of_zero_company_gets_deducted_all_hours_worked(
        self,
        hours_worked: Decimal,
    ) -> None:
        worker = self.member_generator.create_member()
        company = self.company_generator.create_company_record(workers=[worker])
        self._make_fic_zero()
        self.register_hours_worked.execute(
            self.make_request(company.id, worker, hours_worked=hours_worked)
        )
        assert (
            self.balance_checker.get_company_account_balances(company.id).a_account
            == -hours_worked
        )

    def make_request(
        self, company: UUID, worker: UUID, hours_worked: Decimal
    ) -> RegisterHoursWorkedRequest:
        return RegisterHoursWorkedRequest(
            company_id=company,
            worker_id=worker,
            hours_worked=hours_worked,
            registered_hours_worked_id=uuid4(),
        )

    def _make_fic_zero(self) -> None:
        self.plan_generator.create_plan(
            is_public_service=True,
            costs=ProductionCosts(
                labour_cost=Decimal(10),
                means_cost=Decimal(10),
                resource_cost=Decimal(10),
            ),
        )
        assert self.fic_service.calculate_current_payout_factor() == Decimal("0")


class RepeatedRegistrationTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.register_hours_worked = self.injector.get(RegisterHoursWorkedInteractor)
        self.worker = self.member_generator.create_member()
        self.company = self.company_generator.create_company(workers=[self.worker])

    def test_that_record_has_the_requested_id(self) -> None:
        requested_id = uuid4()
        response = self.register(requested_id)
        records = list(self.database_gateway.get_registered_hours_worked())
        assert len(records) == 1
        assert records[0].id == requested_id
        assert response.registered_hours_worked_id == requested_id

    def test_that_second_registration_with_same_id_is_rejected(self) -> None:
        requested_id = uuid4()
        self.register(requested_id)
        response = self.register(requested_id)
        assert response.is_rejected
        assert (
            response.rejection_reason
            == RegisterHoursWorkedResponse.RejectionReason.already_registered
        )

    def test_that_second_registration_with_same_id_creates_no_further_record(
        self,
    ) -> None:
        requested_id = uuid4()
        self.register(requested_id)
        self.register(requested_id)
        assert len(self.database_gateway.get_registered_hours_worked()) == 1

    def test_that_worker_is_credited_only_once_for_same_id(self) -> None:
        requested_id = uuid4()
        self.register(requested_id)
        balance_after_first_registration = (
            self.balance_checker.get_member_account_balance(self.worker)
        )
        self.register(requested_id)
        assert (
            self.balance_checker.get_member_account_balance(self.worker)
            == balance_after_first_registration
        )

    def test_that_company_is_charged_only_once_for_same_id(self) -> None:
        requested_id = uuid4()
        self.register(requested_id)
        self.register(requested_id)
        assert self.balance_checker.get_company_account_balances(
            self.company
        ).a_account == Decimal(-8)

    def test_that_registrations_with_different_ids_create_two_records(self) -> None:
        self.register(uuid4())
        self.register(uuid4())
        assert len(self.database_gateway.get_registered_hours_worked()) == 2

    def register(self, registered_hours_worked_id: UUID) -> RegisterHoursWorkedResponse:
        return self.register_hours_worked.execute(
            RegisterHoursWorkedRequest(
                company_id=self.company,
                worker_id=self.worker,
                hours_worked=Decimal(8),
                registered_hours_worked_id=registered_hours_worked_id,
            )
        )
