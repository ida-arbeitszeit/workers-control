from decimal import Decimal
from uuid import UUID, uuid4

from workers_control.db.repositories import PrivateConsumptionResult

from .base_test_case import ViewTestCase
from .concurrency import first_lookup_by_id_finds_nothing
from .hidden_inputs import find_hidden_input_values


class AuthenticatedMemberTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.member = self.login_member()
        self.url = "/member/register_private_consumption"

    def test_get_returns_200_status(self) -> None:
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_each_get_renders_a_new_consumption_id(self) -> None:
        first = find_hidden_input_values(
            self.client.get(self.url).text, "consumption_id"
        )
        second = find_hidden_input_values(
            self.client.get(self.url).text, "consumption_id"
        )
        assert len(first) == len(second) == 1
        assert UUID(first[0]) != UUID(second[0])

    def test_get_with_invalid_plan_id_returns_error_status(self) -> None:
        response = self.client.get(f"{self.url}?plan_id=not_a_valid_uuid")
        assert response.status_code >= 400

    def test_get_with_unknown_plan_id_returns_404(self) -> None:
        response = self.client.get(f"{self.url}?plan_id={uuid4()}")
        self.assertEqual(response.status_code, 404)

    def test_get_without_plan_id_does_not_render_readonly_plan_id_field(self) -> None:
        response = self.client.get(self.url)
        assert "readonly" not in response.text

    def test_get_with_valid_plan_id_renders_plan_summary_in_html(self) -> None:
        expected_plan_name = "Plan name 1234"
        expected_plan_description = "Plan description 1234"
        plan = self.plan_generator.create_plan(
            product_name=expected_plan_name,
            description=expected_plan_description,
        )
        response = self.client.get(f"{self.url}?plan_id={plan}")
        self.assertEqual(response.status_code, 200)
        assert str(plan) in response.text
        assert expected_plan_name in response.text
        assert expected_plan_description in response.text

    def test_get_with_valid_plan_id_renders_readonly_plan_id_field(self) -> None:
        plan = self.plan_generator.create_plan()
        response = self.client.get(f"{self.url}?plan_id={plan}")
        assert "readonly" in response.text

    def test_get_with_valid_plan_id_renders_cancel_button(self) -> None:
        plan = self.plan_generator.create_plan()
        response = self.client.get(f"{self.url}?plan_id={plan}")
        assert ">Cancel</a>" in response.text

    def test_posting_without_data_results_in_400(self) -> None:
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 400)

    def test_posting_with_invalid_form_data_results_in_400(self) -> None:
        response = self.client.post(
            self.url,
            data=dict(
                consumption_id=str(uuid4()),
                plan_id=uuid4(),
                amount="abc",
            ),
        )
        self.assertEqual(response.status_code, 400)

    def test_posting_with_valid_form_data_results_in_302(self) -> None:
        account = (
            self.database_gateway.get_accounts().owned_by_member(self.member).first()
        )
        assert account
        self.transfer_generator.create_transfer(
            credit_account=account.id,
            value=Decimal(100),
        )
        plan = self.plan_generator.create_plan()
        response = self.client.post(
            self.url,
            data=dict(
                consumption_id=str(uuid4()),
                plan_id=plan,
                amount=2,
            ),
        )
        self.assertEqual(response.status_code, 302)

    def test_posting_with_nonexisting_plan_id_results_in_404(self) -> None:
        response = self.client.post(
            self.url,
            data=dict(
                consumption_id=str(uuid4()),
                plan_id=uuid4(),
                amount=2,
            ),
        )
        self.assertEqual(response.status_code, 404)

    def test_that_concurrent_submission_of_same_form_is_redirected_and_registers_nothing(
        self,
    ) -> None:
        data = dict(
            consumption_id=str(uuid4()),
            plan_id=str(self.plan_generator.create_plan()),
            amount=2,
        )
        self.client.post(self.url, data=data)
        with first_lookup_by_id_finds_nothing(PrivateConsumptionResult):
            response = self.client.post(self.url, data=data)
        self.assertEqual(response.status_code, 302)
        assert len(self.database_gateway.get_private_consumptions()) == 1


class AuthenticatedCompanyTests(ViewTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.login_company()
        self.url = "/member/register_private_consumption"

    def test_company_gets_redirected_when_trying_to_access_consumer_product_view(
        self,
    ) -> None:
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
