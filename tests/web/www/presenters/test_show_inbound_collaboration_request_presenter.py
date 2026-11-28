from uuid import UUID, uuid4

from tests.base_test_case import BaseTestCase
from workers_control.core.interactors.show_inbound_collaboration_request import Response
from workers_control.web.www.presenters.show_inbound_collaboration_request_presenter import (
    ShowInboundCollaborationRequestPresenter,
)


class PresenterTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.presenter = self.injector.get(ShowInboundCollaborationRequestPresenter)

    def test_that_collaboration_summary_url_leads_to_summary_of_correct_collaboration(
        self,
    ) -> None:
        collab_id = uuid4()
        expected_url = self.url_index.get_collab_summary_url(collab_id=collab_id)
        response = self._create_interactor_response(collaboration_id=collab_id)
        view_model = self.presenter.present(response)
        assert view_model.collaboration_summary_url == expected_url

    def test_that_collaboration_name_is_passed_through_from_interactor_response(
        self,
    ) -> None:
        expected_name = "collab name 1234"
        response = self._create_interactor_response(collaboration_name=expected_name)
        view_model = self.presenter.present(response)
        assert view_model.collaboration_name == expected_name

    def test_that_collaboration_id_is_same_as_in_interactor_response(self) -> None:
        collab_id = uuid4()
        response = self._create_interactor_response(collaboration_id=collab_id)
        view_model = self.presenter.present(response)
        assert view_model.collaboration_id == f"{collab_id}"

    def test_that_plan_details_url_leads_to_details_page_of_correct_plan(self) -> None:
        plan_id = uuid4()
        expected_url = self.url_index.get_plan_details_url(plan_id)
        response = self._create_interactor_response(plan_id=plan_id)
        view_model = self.presenter.present(response)
        assert view_model.plan_details_url == expected_url

    def test_that_plan_product_name_is_passed_through_from_interactor_response(
        self,
    ) -> None:
        expected_name = "plan product name 1234"
        response = self._create_interactor_response(plan_product_name=expected_name)
        view_model = self.presenter.present(response)
        assert view_model.plan_product_name == expected_name

    def test_that_plan_id_is_same_as_in_interactor_response(self) -> None:
        plan_id = uuid4()
        response = self._create_interactor_response(plan_id=plan_id)
        view_model = self.presenter.present(response)
        assert view_model.plan_id == f"{plan_id}"

    def test_that_deny_collaboration_request_url_is_correct(self) -> None:
        view_model = self.presenter.present(self._create_interactor_response())
        assert (
            view_model.deny_collaboration_request_url
            == self.url_index.get_deny_collaboration_request_url()
        )

    def test_that_accept_collaboration_request_url_is_correct(self) -> None:
        view_model = self.presenter.present(self._create_interactor_response())
        assert (
            view_model.accept_collaboration_request_url
            == self.url_index.get_accept_collaboration_request_url()
        )

    def test_navbar_shows_two_items(self) -> None:
        view_model = self.presenter.present(self._create_interactor_response())
        assert len(view_model.navbar_items) == 2

    def test_navbar_shows_my_collaborations_as_parent_page(self) -> None:
        view_model = self.presenter.present(self._create_interactor_response())
        parent = view_model.navbar_items[0]
        assert parent.text == self.translator.gettext("My collaborations")
        assert parent.url == self.url_index.get_my_collaborations_url()

    def test_navbar_shows_incoming_collaboration_request_as_current_page(
        self,
    ) -> None:
        view_model = self.presenter.present(self._create_interactor_response())
        current = view_model.navbar_items[1]
        assert current.text == self.translator.gettext("Incoming collaboration request")
        assert current.url is None

    def _create_interactor_response(
        self,
        collaboration_id: UUID | None = None,
        collaboration_name: str | None = None,
        plan_id: UUID | None = None,
        plan_product_name: str | None = None,
    ) -> Response:
        if collaboration_id is None:
            collaboration_id = uuid4()
        if collaboration_name is None:
            collaboration_name = "Some collab name"
        if plan_id is None:
            plan_id = uuid4()
        if plan_product_name is None:
            plan_product_name = "Some product name"
        return Response(
            collaboration_id=collaboration_id,
            collaboration_name=collaboration_name,
            plan_id=plan_id,
            plan_product_name=plan_product_name,
        )
