from dataclasses import dataclass
from typing import Optional, assert_never

from workers_control.core.interactors.register_hours_worked import (
    RegisterHoursWorkedResponse,
)
from workers_control.web.notification import Notifier
from workers_control.web.url_index import UrlIndex
from workers_control.web.www.controllers.register_hours_worked_controller import (
    ControllerRejection,
)
from workers_control.web.www.navbar import NavbarItem

from ...translator import Translator


@dataclass
class InteractorResponseViewModel:
    status_code: int
    redirect_url: Optional[str]


@dataclass
class RegisterHoursWorkedPresenter:
    notifier: Notifier
    translator: Translator
    url_index: UrlIndex

    def create_navbar_items(self) -> list[NavbarItem]:
        return [
            NavbarItem(
                text=self.translator.gettext("Registered working hours"),
                url=self.url_index.get_registered_hours_worked_url(),
            ),
            NavbarItem(
                text=self.translator.gettext("Register hours worked"),
                url=None,
            ),
        ]

    def present_interactor_response(
        self, response: RegisterHoursWorkedResponse
    ) -> InteractorResponseViewModel:
        match response.rejection_reason:
            case None:
                self.notifier.display_info(
                    self.translator.gettext("Labour hours successfully registered")
                )
                return self._redirect_to_registered_hours_worked()
            case RegisterHoursWorkedResponse.RejectionReason.already_registered:
                self.notifier.display_info(
                    self.translator.gettext(
                        "This form was submitted more than once. Only the first submission was registered."
                    )
                )
                return self._redirect_to_registered_hours_worked()
            case RegisterHoursWorkedResponse.RejectionReason.worker_not_at_company:
                self.notifier.display_warning(
                    self.translator.gettext(
                        "This worker does not work in your company."
                    )
                )
                return InteractorResponseViewModel(status_code=404, redirect_url=None)
            case (
                RegisterHoursWorkedResponse.RejectionReason.hours_worked_must_be_positive
            ):
                self.notifier.display_warning(
                    self.translator.gettext(
                        "The number of hours must be greater than zero."
                    )
                )
                return InteractorResponseViewModel(status_code=400, redirect_url=None)
            case _:
                assert_never(response.rejection_reason)

    def _redirect_to_registered_hours_worked(self) -> InteractorResponseViewModel:
        return InteractorResponseViewModel(
            status_code=302,
            redirect_url=self.url_index.get_registered_hours_worked_url(),
        )

    def present_controller_warnings(
        self, controller_rejection: ControllerRejection
    ) -> None:
        match controller_rejection.reason:
            case ControllerRejection.RejectionReason.invalid_input:
                message = self.translator.gettext("Invalid input")
            case ControllerRejection.RejectionReason.negative_amount:
                message = self.translator.gettext("A negative amount is not allowed.")
            case ControllerRejection.RejectionReason.invalid_form_id:
                message = self.translator.gettext(
                    "The form could not be processed. Please submit it again."
                )
            case _:
                assert_never(controller_rejection.reason)
        self.notifier.display_warning(message)
