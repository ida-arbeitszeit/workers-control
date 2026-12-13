from tests.base_test_case import BaseTestCase
from workers_control.web.www.presenters.delete_account_presenter import (
    DeleteAccountPresenter,
)


class DeleteAccountPresenterTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.presenter = self.injector.get(DeleteAccountPresenter)

    def test_navbar_has_two_items(self) -> None:
        items = self.presenter.create_navbar_items()
        assert len(items) == 2

    def test_navbar_shows_user_account_as_parent_page(self) -> None:
        items = self.presenter.create_navbar_items()
        assert items[0].text == self.translator.gettext("User account")
        assert items[0].url == self.url_index.get_user_account_details_url()

    def test_navbar_shows_delete_account_as_current_page(self) -> None:
        items = self.presenter.create_navbar_items()
        assert items[1].text == self.translator.gettext("Delete account")
        assert items[1].url is None
