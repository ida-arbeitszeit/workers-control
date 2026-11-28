from uuid import UUID, uuid4

from tests.base_test_case import BaseTestCase
from workers_control.core.interactors.show_inbound_collaboration_request import (
    Request,
    ShowInboundCollaborationRequestInteractor,
)


class ShowInboundCollaborationRequestTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.interactor = self.injector.get(ShowInboundCollaborationRequestInteractor)

    def test_none_is_returned_when_plan_does_not_exist(self) -> None:
        response = self.interactor.show(self.create_request(plan_id=uuid4()))
        assert response is None

    def test_none_is_returned_when_collaboration_does_not_exist(self) -> None:
        response = self.interactor.show(self.create_request(collaboration_id=uuid4()))
        assert response is None

    def test_that_response_is_not_none_when_collaboration_and_plan_id_exist(
        self,
    ) -> None:
        response = self.interactor.show(self.create_request())
        assert response is not None

    def test_same_collaboration_id_from_request_is_returned(self) -> None:
        collaboration_id = self.collaboration_generator.create_collaboration()
        response = self.interactor.show(
            self.create_request(collaboration_id=collaboration_id)
        )
        assert response
        assert response.collaboration_id == collaboration_id

    def test_collaboration_name_from_requested_collaboration_is_returned(self) -> None:
        expected_collab_name = "Some collab name"
        collaboration_id = self.collaboration_generator.create_collaboration(
            name=expected_collab_name
        )
        response = self.interactor.show(
            self.create_request(collaboration_id=collaboration_id)
        )
        assert response
        assert response.collaboration_name == expected_collab_name

    def test_same_plan_id_from_request_is_returned(self) -> None:
        plan_id = self.plan_generator.create_plan()
        response = self.interactor.show(self.create_request(plan_id=plan_id))
        assert response
        assert response.plan_id == plan_id

    def test_plan_product_name_from_requesting_plan_is_returned(self) -> None:
        expected_product_name = "Some plan product name"
        plan_id = self.plan_generator.create_plan(product_name=expected_product_name)
        response = self.interactor.show(self.create_request(plan_id=plan_id))
        assert response
        assert response.plan_product_name == expected_product_name

    def create_request(
        self, collaboration_id: UUID | None = None, plan_id: UUID | None = None
    ) -> Request:
        if collaboration_id is None:
            collaboration_id = self.collaboration_generator.create_collaboration()
        if plan_id is None:
            plan_id = self.plan_generator.create_plan()
        return Request(
            collaboration_id=collaboration_id,
            plan_id=plan_id,
        )
