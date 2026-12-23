from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from parameterized import parameterized

from tests.base_test_case import BaseTestCase
from tests.web.www.request import FakeRequest
from workers_control.core.interactors.register_private_consumption_of_basic_service import (
    RegisterPrivateConsumptionOfBasicServiceRequest,
)
from workers_control.web.www.controllers.register_private_consumption_of_basic_service_controller import (
    FormError,
    ImportFormDataResult,
    RegisterPrivateConsumptionOfBasicServiceController,
)
from workers_control.web.www.response import Redirect


class RegisterPrivateConsumptionOfBasicServiceControllerTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.controller = self.injector.get(
            RegisterPrivateConsumptionOfBasicServiceController
        )
        self.session.login_member(uuid4())

    def test_form_error_when_basic_service_id_and_amount_are_empty(self) -> None:
        result = self._process_form(basic_service_id="", amount="")
        assert isinstance(result, FormError)

    def test_amount_error_message_when_amount_is_empty(self) -> None:
        result = self._process_form(amount="")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("You must specify an amount.")
        ]

    def test_form_error_when_basic_service_id_is_empty(self) -> None:
        result = self._process_form(basic_service_id="")
        assert isinstance(result, FormError)

    def test_form_error_when_basic_service_id_is_not_a_valid_uuid(self) -> None:
        result = self._process_form(basic_service_id="1872da")
        assert isinstance(result, FormError)

    def test_form_error_when_amount_is_negative(self) -> None:
        result = self._process_form(amount="-1")
        assert isinstance(result, FormError)

    def test_form_error_when_amount_is_zero(self) -> None:
        result = self._process_form(amount="0")
        assert isinstance(result, FormError)

    def test_form_error_when_amount_contains_letters(self) -> None:
        result = self._process_form(amount="1a")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("This is not a valid number.")
        ]

    def test_basic_service_id_error_message_for_empty_string(self) -> None:
        result = self._process_form(basic_service_id="", amount="")
        assert isinstance(result, FormError)
        assert result.form.basic_service_id_errors == [
            self.translator.gettext("Basic service ID is invalid.")
        ]

    def test_basic_service_id_error_message_for_invalid_uuid(self) -> None:
        result = self._process_form(basic_service_id="aa18781hh")
        assert isinstance(result, FormError)
        assert result.form.basic_service_id_errors == [
            self.translator.gettext("Basic service ID is invalid.")
        ]

    def test_amount_error_message_for_negative_amount(self) -> None:
        result = self._process_form(amount="-1")
        assert isinstance(result, FormError)
        assert result.form.amount_errors == [
            self.translator.gettext("Must be a number larger than zero.")
        ]

    def test_both_field_errors_present_when_both_empty(self) -> None:
        result = self._process_form(amount="", basic_service_id="")
        assert isinstance(result, FormError)
        assert result.form.basic_service_id_errors
        assert result.form.amount_errors

    @parameterized.expand([("1",), ("1.5",), ("0.25",)])
    def test_decimal_amount_is_accepted_and_returned(self, amount: str) -> None:
        result = self._process_form(amount=amount)
        assert isinstance(result, RegisterPrivateConsumptionOfBasicServiceRequest)
        assert result.amount == Decimal(amount)

    def test_correct_basic_service_uuid_is_returned(self) -> None:
        bs_uuid = uuid4()
        result = self._process_form(basic_service_id=str(bs_uuid))
        assert isinstance(result, RegisterPrivateConsumptionOfBasicServiceRequest)
        assert result.basic_service == bs_uuid

    def test_consumer_from_session_is_returned(self) -> None:
        consumer = uuid4()
        self.session.login_member(consumer)
        result = self._process_form()
        assert isinstance(result, RegisterPrivateConsumptionOfBasicServiceRequest)
        assert result.consumer == consumer

    def test_logged_out_user_is_redirected_to_member_login(self) -> None:
        self.session.logout()
        result = self._process_form()
        assert isinstance(result, Redirect)
        assert result.url == self.url_index.get_member_login_url()

    def test_correct_consumption_id_is_returned(self) -> None:
        consumption_id = uuid4()
        result = self._process_form(consumption_id=str(consumption_id))
        assert isinstance(result, RegisterPrivateConsumptionOfBasicServiceRequest)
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
        basic_service_id: Optional[str] = None,
        amount: Optional[str] = None,
        consumption_id: Optional[str] = None,
    ) -> ImportFormDataResult:
        request = FakeRequest()
        request.set_form(
            "consumption_id",
            str(uuid4()) if consumption_id is None else consumption_id,
        )
        if basic_service_id is None:
            request.set_form("basic_service_id", str(uuid4()))
        else:
            request.set_form("basic_service_id", basic_service_id)
        if amount is None:
            request.set_form("amount", "1")
        else:
            request.set_form("amount", amount)
        return self.controller.import_form_data(request=request)
