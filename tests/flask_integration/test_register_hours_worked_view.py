from uuid import UUID, uuid4

from workers_control.db.repositories import RegisteredHoursWorkedResult

from .base_test_case import ViewTestCase
from .concurrency import first_lookup_by_id_finds_nothing
from .hidden_inputs import find_hidden_input_values


class AuthenticatedCompanyTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.company = self.login_company()
        self.url = "company/register_hours_worked"

    def test_company_gets_200_when_accessing_page(self) -> None:
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_posting_without_data_results_in_400(self) -> None:
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 400)

    def test_company_gets_302_when_posting_correct_data(self) -> None:
        worker = self.member_generator.create_member()
        self.worker_affiliation_generator.add_workers_to_company(self.company, [worker])
        response = self.client.post(
            self.url,
            data=dict(
                registered_hours_worked_id=str(uuid4()),
                member_id=str(worker),
                amount="10",
            ),
        )
        self.assertEqual(response.status_code, 302)

    def test_company_gets_404_when_posting_incorrect_data_with_worker_not_in_company(
        self,
    ) -> None:
        worker = self.member_generator.create_member()
        response = self.client.post(
            self.url,
            data=dict(
                registered_hours_worked_id=str(uuid4()),
                member_id=str(worker),
                amount="10",
            ),
        )
        self.assertEqual(response.status_code, 404)

    def test_company_gets_400_when_posting_incorrect_data_with_negative_amount(
        self,
    ) -> None:
        worker = self.member_generator.create_member()
        self.worker_affiliation_generator.add_workers_to_company(self.company, [worker])
        response = self.client.post(
            self.url,
            data=dict(
                registered_hours_worked_id=str(uuid4()),
                member_id=str(worker),
                amount="-10",
            ),
        )
        self.assertEqual(response.status_code, 400)

    def test_each_get_renders_a_new_registered_hours_worked_id(self) -> None:
        worker = self.member_generator.create_member()
        self.worker_affiliation_generator.add_workers_to_company(self.company, [worker])
        first = find_hidden_input_values(
            self.client.get(self.url).text, "registered_hours_worked_id"
        )
        second = find_hidden_input_values(
            self.client.get(self.url).text, "registered_hours_worked_id"
        )
        assert len(first) == len(second) == 1
        assert UUID(first[0]) != UUID(second[0])

    def test_that_concurrent_submission_of_same_form_is_redirected_and_registers_nothing(
        self,
    ) -> None:
        worker = self.member_generator.create_member()
        self.worker_affiliation_generator.add_workers_to_company(self.company, [worker])
        data = dict(
            registered_hours_worked_id=str(uuid4()),
            member_id=str(worker),
            amount="8",
        )
        self.client.post(self.url, data=data)
        with first_lookup_by_id_finds_nothing(RegisteredHoursWorkedResult):
            response = self.client.post(self.url, data=data)
        self.assertEqual(response.status_code, 302)
        assert len(self.database_gateway.get_registered_hours_worked()) == 1
