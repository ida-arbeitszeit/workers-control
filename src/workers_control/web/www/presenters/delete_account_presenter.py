from dataclasses import dataclass

from ...translator import Translator
from ...url_index import UrlIndex
from ..navbar import NavbarItem


@dataclass
class DeleteAccountPresenter:
    url_index: UrlIndex
    translator: Translator

    def create_navbar_items(self) -> list[NavbarItem]:
        return [
            NavbarItem(
                text=self.translator.gettext("User account"),
                url=self.url_index.get_user_account_details_url(),
            ),
            NavbarItem(text=self.translator.gettext("Delete account"), url=None),
        ]
