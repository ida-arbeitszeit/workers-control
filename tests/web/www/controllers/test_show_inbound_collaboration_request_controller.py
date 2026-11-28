from uuid import uuid4

from parameterized import parameterized

from tests.base_test_case import BaseTestCase
from tests.web.www.request import FakeRequest
from workers_control.web.www.controllers.show_inbound_collaboration_request_controller import (
    ShowInboundCollaborationRequestController,
)


class ControllerTests(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.controller = self.injector.get(ShowInboundCollaborationRequestController)

    def test_that_none_is_returned_when_wrong_plan_key_in_query(self) -> None:
        interactor_request = self.controller.create_interactor_request(
            self._create_web_request(plan_key="wrong_key")
        )
        assert interactor_request is None

    def test_that_none_is_returned_when_wrong_collaboration_key_in_query(self) -> None:
        interactor_request = self.controller.create_interactor_request(
            self._create_web_request(collaboration_key="wrong_key")
        )
        assert interactor_request is None

    @parameterized.expand([("not a uuid"), (""), ("123")])
    def test_that_none_is_returned_when_malformed_plan_id(self, plan_id: str) -> None:
        interactor_request = self.controller.create_interactor_request(
            self._create_web_request(plan_id=plan_id)
        )
        assert interactor_request is None

    @parameterized.expand([("not a uuid"), (""), ("123")])
    def test_that_none_is_returned_when_malformed_collaboration_id(
        self, collaboration_id: str
    ) -> None:
        interactor_request = self.controller.create_interactor_request(
            self._create_web_request(collaboration_id=collaboration_id)
        )
        assert interactor_request is None

    def test_that_interactor_request_creation_can_succeed(self) -> None:
        interactor_request = self.controller.create_interactor_request(
            self._create_web_request()
        )
        assert interactor_request is not None

    def test_that_plan_id_and_collaboration_id_from_query_are_returned_on_success(
        self,
    ) -> None:
        expected_collaboration_id, expected_plan_id = uuid4(), uuid4()
        interactor_request = self.controller.create_interactor_request(
            self._create_web_request(
                collaboration_id=f"{expected_collaboration_id}",
                plan_id=f"{expected_plan_id}",
            )
        )
        assert interactor_request
        assert interactor_request.collaboration_id == expected_collaboration_id
        assert interactor_request.plan_id == expected_plan_id

    def _create_web_request(
        self,
        plan_key: str = "plan_id",
        collaboration_key: str = "collaboration_id",
        plan_id: str | None = None,
        collaboration_id: str | None = None,
    ) -> FakeRequest:
        if plan_id is None:
            plan_id = f"{uuid4()}"
        if collaboration_id is None:
            collaboration_id = f"{uuid4()}"
        return FakeRequest(
            query_string=[(plan_key, plan_id), (collaboration_key, collaboration_id)]
        )
