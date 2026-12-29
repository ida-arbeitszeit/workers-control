from typing import Optional
from uuid import UUID, uuid4

from parameterized import parameterized

from tests.base_test_case import BaseTestCase
from tests.web.www.request import FakeRequest
from workers_control.core.interactors.register_private_consumption import (
    RegisterPrivateConsumptionRequest,
)
from workers_control.web.www.controllers.register_private_consumption_controller import (
    FormError,
    RegisterPrivateConsumptionController,
    ViewModel,
)
from workers_control.web.www.response import Redirect


class RegisterPrivateConsumptionControllerTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.controller = self.injector.get(RegisterPrivateConsumptionController)
        self.session.login_member(uuid4())

    def test_error_is_returned_when_form_data_is_empty_strings(self) -> None:
        result = self._process_form(plan_id="", amount="")
        assert isinstance(result, FormError)

    def test_errors_message_when_amount_is_empty(self) -> None:
        result = self._process_form(amount="")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("You must specify an amount.")
        ]

    def test_error_is_returned_when_plan_id_is_emtpy(self) -> None:
        result = self._process_form(plan_id="")
        assert isinstance(result, FormError)

    def test_error_is_returned_when_plan_id_is_not_a_valid_uuid(self) -> None:
        result = self._process_form(plan_id="1872da")
        assert isinstance(result, FormError)

    def test_error_is_returned_when_amount_is_empty(self) -> None:
        result = self._process_form(amount="")
        assert isinstance(result, FormError)

    def test_error_is_returned_when_amount_is_negative(self) -> None:
        result = self._process_form(amount="-1")
        assert isinstance(result, FormError)

    def test_error_is_returned_when_amount_is_zero(self) -> None:
        result = self._process_form(amount="0")
        assert isinstance(result, FormError)

    @parameterized.expand(
        [
            ("1.1",),
            ("-1.1",),
        ]
    )
    def test_error_is_returned_when_amount_is_a_floating_number(
        self, amount: str
    ) -> None:
        result = self._process_form(amount=amount)
        assert isinstance(result, FormError)

    def test_correct_error_message_returned_for_plan_id_when_form_data_is_empty_string(
        self,
    ) -> None:
        result = self._process_form(plan_id="", amount="")
        assert isinstance(result, FormError)
        assert result.form.plan_id_errors == [
            self.translator.gettext("Plan ID is invalid.")
        ]

    def test_correct_error_message_returned_when_plan_id_is_invalid_uuid(
        self,
    ) -> None:
        result = self._process_form(plan_id="aa18781hh")
        assert isinstance(result, FormError)
        assert result.form.plan_id_errors == [
            self.translator.gettext("Plan ID is invalid.")
        ]

    def test_correct_error_message_returned_when_amount_is_negative_int_string(
        self,
    ) -> None:
        result = self._process_form(amount="-1")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("Must be a number larger than zero.")
        ]

    def test_correct_error_message_returned_when_amount_is_positive_float_string(
        self,
    ) -> None:
        result = self._process_form(amount="1.1")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("This is not an integer."),
        ]

    def test_correct_error_message_returned_when_amount_is_negative_float_string(
        self,
    ) -> None:
        result = self._process_form(amount="-1.1")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("This is not an integer."),
        ]

    def test_correct_error_message_returned_when_amount_string_contains_letters(
        self,
    ) -> None:
        result = self._process_form(amount="1a")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("This is not an integer.")
        ]

    def test_that_amount_and_plan_id_field_have_errors_messages_when_both_are_empty(
        self,
    ) -> None:
        result = self._process_form(amount="", plan_id="")
        assert isinstance(result, FormError)
        assert result.form.plan_id_errors
        assert result.form.amount_errors

    def test_correct_amount_is_returned(self) -> None:
        result = self._process_form(amount="1234")
        assert isinstance(result, RegisterPrivateConsumptionRequest)
        self.assertEqual(result.amount, 1234)

    def test_correct_plan_uuid_is_returned(self) -> None:
        plan_uuid = uuid4()
        result = self._process_form(plan_id=str(plan_uuid))
        assert isinstance(result, RegisterPrivateConsumptionRequest)
        self.assertEqual(result.plan, plan_uuid)

    def test_correct_buyer_is_returned(self) -> None:
        buyer_uuid = uuid4()
        self.session.login_member(buyer_uuid)
        result = self._process_form()
        assert isinstance(result, RegisterPrivateConsumptionRequest)
        assert result.consumer == buyer_uuid

    def test_that_a_logged_out_user_is_redirected_to_the_member_login_page(
        self,
    ) -> None:
        self.session.logout()
        result = self._process_form()
        assert isinstance(result, Redirect)
        assert result.url == self.url_index.get_member_login_url()

    def test_correct_consumption_id_is_returned(self) -> None:
        consumption_id = uuid4()
        result = self._process_form(consumption_id=str(consumption_id))
        assert isinstance(result, RegisterPrivateConsumptionRequest)
        assert result.consumption_id == consumption_id

    @parameterized.expand(
        [
            ("",),
            ("not-a-uuid",),
        ]
    )
    def test_general_error_is_returned_when_consumption_id_is_invalid(
        self, consumption_id: str
    ) -> None:
        result = self._process_form(consumption_id=consumption_id)
        assert isinstance(result, FormError)
        assert result.form.general_errors == [
            self.translator.gettext(
                "The form could not be processed. Please submit it again."
            )
        ]

    def test_form_with_errors_keeps_valid_consumption_id(self) -> None:
        consumption_id = uuid4()
        result = self._process_form(amount="", consumption_id=str(consumption_id))
        assert isinstance(result, FormError)
        assert result.form.consumption_id_value == str(consumption_id)

    def test_form_with_errors_gets_new_valid_consumption_id_when_submitted_one_is_invalid(
        self,
    ) -> None:
        result = self._process_form(consumption_id="not-a-uuid")
        assert isinstance(result, FormError)
        assert UUID(result.form.consumption_id_value)

    def _process_form(
        self,
        plan_id: Optional[str] = None,
        amount: Optional[str] = None,
        consumption_id: Optional[str] = None,
    ) -> ViewModel:
        request = FakeRequest()
        request.set_form(
            "consumption_id",
            str(uuid4()) if consumption_id is None else consumption_id,
        )
        if plan_id is None:
            request.set_form("plan_id", str(uuid4()))
        else:
            request.set_form("plan_id", plan_id)
        if amount is None:
            request.set_form("amount", "1")
        else:
            request.set_form("amount", amount)
        return self.controller.import_form_data(request=request)
