from uuid import uuid4

from tests.base_test_case import BaseTestCase
from tests.web.www.forms import RegisterProductiveConsumptionFakeForm
from workers_control.core.interactors.register_productive_consumption import (
    RegisterProductiveConsumptionRequest,
)
from workers_control.core.records import ConsumptionType
from workers_control.web.www.controllers.register_productive_consumption_controller import (
    RegisterProductiveConsumptionController,
)


class AuthenticatedCompanyTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.expected_user_id = uuid4()
        self.session.login_company(self.expected_user_id)
        self.controller = self.injector.get(RegisterProductiveConsumptionController)

    def test_interactor_request_gets_returned_when_correct_input_data(self) -> None:
        output = self.controller.process_input_data(self.get_fake_form())
        self.assertIsInstance(output, RegisterProductiveConsumptionRequest)

    def test_successfull_interactor_request_has_correct_consumer_id(self) -> None:
        output = self.controller.process_input_data(self.get_fake_form())
        self.assertEqual(output.consumer, self.expected_user_id)

    def test_successfull_interactor_request_has_correct_plan_id(self) -> None:
        expected_plan_id = uuid4()
        output = self.controller.process_input_data(
            self.get_fake_form(plan_id=str(expected_plan_id))
        )
        self.assertEqual(output.plan, expected_plan_id)

    def test_successfull_interactor_request_has_plan_id_with_stripped_whitespaces(
        self,
    ) -> None:
        expected_plan_id = uuid4()
        form_input_plan_id = f"  {expected_plan_id}   "
        output = self.controller.process_input_data(
            self.get_fake_form(plan_id=form_input_plan_id)
        )
        self.assertEqual(output.plan, expected_plan_id)

    def test_successfull_interactor_request_has_correct_amount(self) -> None:
        expected_amount = 10
        output = self.controller.process_input_data(self.get_fake_form(amount="10"))
        self.assertEqual(output.amount, expected_amount)

    def test_successfull_interactor_request_has_correct_type_of_consumption_of_fixed_means_of_production(
        self,
    ) -> None:
        expected_type_of_consumption = ConsumptionType.means_of_prod
        assert self.get_fake_form().type_of_consumption_field().get_value() == "fixed"
        output = self.controller.process_input_data(self.get_fake_form())
        self.assertEqual(output.consumption_type, expected_type_of_consumption)

    def test_successfull_interactor_request_has_correct_type_of_consumption_of_liquid_means(
        self,
    ) -> None:
        expected_type_of_consumption = ConsumptionType.raw_materials
        output = self.controller.process_input_data(
            self.get_fake_form(type_of_consumption="liquid")
        )
        self.assertEqual(output.consumption_type, expected_type_of_consumption)

    def test_error_is_raised_if_amount_field_is_empty(self) -> None:
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(self.get_fake_form(amount=""))

    def test_error_is_raised_if_plan_id_field_is_empty(self) -> None:
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(self.get_fake_form(plan_id=""))

    def test_error_is_raised_if_type_of_consumption_field_is_empty(self) -> None:
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(
                self.get_fake_form(type_of_consumption="")
            )

    def test_correct_error_message_when_amount_is_negative(self) -> None:
        form = self.get_fake_form(amount="-1")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.amount_field().errors,
            [self.translator.gettext("Must be a number larger than zero.")],
        )

    def test_correct_error_message_when_amount_is_float_string(self) -> None:
        form = self.get_fake_form(amount="1.1")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.amount_field().errors,
            [self.translator.gettext("This is not an integer.")],
        )

    def test_correct_error_message_returned_when_amount_string_contains_letters(
        self,
    ) -> None:
        form = self.get_fake_form(amount="1a")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.amount_field().errors,
            [self.translator.gettext("This is not an integer.")],
        )

    def test_correct_error_message_returned_for_plan_id_when_form_data_is_empty_string(
        self,
    ) -> None:
        form = self.get_fake_form(plan_id="")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.plan_id_field().errors, [self.translator.gettext("Invalid ID.")]
        )

    def test_correct_error_message_returned_when_plan_id_is_invalid_uuid(
        self,
    ) -> None:
        form = self.get_fake_form(plan_id="aa18781hh")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.plan_id_field().errors,
            [self.translator.gettext("Invalid ID.")],
        )

    def test_correct_error_message_returned_when_category_is_empty(
        self,
    ) -> None:
        form = self.get_fake_form(type_of_consumption="")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.type_of_consumption_field().errors,
            [self.translator.gettext("This field is required.")],
        )

    def test_successfull_interactor_request_has_correct_consumption_id(
        self,
    ) -> None:
        expected_consumption_id = uuid4()
        output = self.controller.process_input_data(
            self.get_fake_form(consumption_id=str(expected_consumption_id))
        )
        self.assertEqual(output.consumption_id, expected_consumption_id)

    def test_error_is_raised_if_consumption_id_field_is_empty(self) -> None:
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(self.get_fake_form(consumption_id=""))

    def test_correct_error_message_returned_when_consumption_id_is_invalid_uuid(
        self,
    ) -> None:
        form = self.get_fake_form(consumption_id="not-a-uuid")
        with self.assertRaises(self.controller.FormError):
            self.controller.process_input_data(form)
        self.assertEqual(
            form.consumption_id_field().errors,
            [
                self.translator.gettext(
                    "The form could not be processed. Please submit it again."
                )
            ],
        )

    def get_fake_form(
        self,
        amount: str = "10",
        plan_id: str = str(uuid4()),
        type_of_consumption: str = "fixed",
        consumption_id: str | None = None,
    ) -> RegisterProductiveConsumptionFakeForm:
        return RegisterProductiveConsumptionFakeForm(
            amount=amount,
            plan_id=plan_id,
            type_of_consumption=type_of_consumption,
            consumption_id=str(uuid4()) if consumption_id is None else consumption_id,
        )
