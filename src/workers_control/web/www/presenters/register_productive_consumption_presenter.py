from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from workers_control.core.interactors.register_productive_consumption import (
    RegisterProductiveConsumptionResponse,
)
from workers_control.web.translator import Translator
from workers_control.web.url_index import UrlIndex
from workers_control.web.www.navbar import NavbarItem

from ...notification import Notifier


@dataclass
class RegisterProductiveConsumptionPresenter:
    @dataclass
    class ViewModel:
        redirect_url: Optional[str]

    user_notifier: Notifier
    trans: Translator
    url_index: UrlIndex

    def create_navbar_items(self) -> list[NavbarItem]:
        return [
            NavbarItem(
                text=self.trans.gettext("Offers"),
                url=self.url_index.get_query_offers_url(),
            ),
            NavbarItem(
                text=self.trans.gettext("Registration of productive consumption"),
                url=None,
            ),
        ]

    def present(
        self, interactor_response: RegisterProductiveConsumptionResponse
    ) -> ViewModel:
        redirect_url: Optional[str] = None

        reasons = interactor_response.RejectionReason
        if interactor_response.rejection_reason is None:
            self.user_notifier.display_info(
                self.trans.gettext("Successfully registered.")
            )
            redirect_url = self.url_index.get_company_consumptions_url()
        elif interactor_response.rejection_reason == reasons.already_registered:
            self.user_notifier.display_info(
                self.trans.gettext(
                    "This form was submitted more than once. Only the first submission was registered."
                )
            )
            redirect_url = self.url_index.get_company_consumptions_url()
        elif interactor_response.rejection_reason == reasons.plan_not_found:
            self.user_notifier.display_warning(
                self.trans.gettext("Plan does not exist.")
            )
        elif interactor_response.rejection_reason == reasons.plan_is_not_active:
            self.user_notifier.display_warning(
                self.trans.gettext(
                    "The specified plan has expired. Please contact the provider to obtain a current plan ID."
                )
            )
        elif (
            interactor_response.rejection_reason
            == reasons.cannot_consume_public_service
        ):
            self.user_notifier.display_warning(
                self.trans.gettext(
                    "Registration failed. Companies cannot acquire public products."
                )
            )
        elif interactor_response.rejection_reason == reasons.consumer_is_planner:
            self.user_notifier.display_warning(
                self.trans.gettext(
                    "Registration failed. Companies cannot acquire their own products."
                )
            )
        else:
            self.user_notifier.display_warning(
                self.trans.gettext("The specified type of consumption is invalid.")
            )
        return self.ViewModel(redirect_url=redirect_url)
