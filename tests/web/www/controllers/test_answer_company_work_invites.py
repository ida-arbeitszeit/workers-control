from __future__ import annotations

from typing import Any, Callable, cast
from uuid import uuid4

from tests.base_test_case import BaseTestCase
from tests.web.www.request import FakeRequest
from workers_control.core.interactors.answer_company_work_invite import (
    AnswerCompanyWorkInviteRequest,
)
from workers_control.web.www.controllers.answer_company_work_invite_controller import (
    AnswerCompanyWorkInviteController,
)


class SubBaseTestCase(BaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.controller = self.injector.get(AnswerCompanyWorkInviteController)

    def _get_request(self, is_accepted: str | None = "true") -> FakeRequest:
        request = FakeRequest()
        if is_accepted is not None:
            request.set_form("is_accepted", is_accepted)
        return request

    def assertSuccess(
        self,
        candidate: Any,
        condition: Callable[[AnswerCompanyWorkInviteRequest], bool],
    ) -> None:
        self.assertIsInstance(candidate, AnswerCompanyWorkInviteRequest)
        self.assertTrue(condition(cast(AnswerCompanyWorkInviteRequest, candidate)))


class AnonymousUserTests(SubBaseTestCase):
    def test_that_controller_returns_none_when_importing_form_data_from_anonymous_user(
        self,
    ) -> None:
        self.assertIsNone(
            self.controller.import_form_data(self._get_request(), invite_id=uuid4())
        )


class LoggedInUsertests(SubBaseTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.requesting_user = uuid4()
        self.session.login_member(member=self.requesting_user)

    def test_controller_returns_not_none_for_logged_in_user_when_importing_form_data(
        self,
    ) -> None:
        self.assertIsNotNone(
            self.controller.import_form_data(self._get_request(), invite_id=uuid4())
        )

    def test_request_contains_correct_uuid_from_form_data(
        self,
    ) -> None:
        expected_uuid = uuid4()
        request = self.controller.import_form_data(
            self._get_request(),
            invite_id=expected_uuid,
        )
        self.assertSuccess(request, lambda r: r.invite_id == expected_uuid)

    def test_when_form_rejects_invite_then_render_request_that_rejects_invite(
        self,
    ) -> None:
        request = self.controller.import_form_data(
            self._get_request(is_accepted="false"),
            invite_id=uuid4(),
        )
        self.assertSuccess(request, lambda r: not r.is_accepted)

    def test_when_form_accepts_invite_then_render_request_that_accepts_invite(
        self,
    ) -> None:
        request = self.controller.import_form_data(
            self._get_request(is_accepted="true"),
            invite_id=uuid4(),
        )
        self.assertSuccess(request, lambda r: r.is_accepted)

    def test_when_form_has_no_answer_then_render_request_that_rejects_invite(
        self,
    ) -> None:
        request = self.controller.import_form_data(
            self._get_request(is_accepted=None),
            invite_id=uuid4(),
        )
        self.assertSuccess(request, lambda r: not r.is_accepted)

    def test_when_form_has_unknown_answer_then_render_request_that_rejects_invite(
        self,
    ) -> None:
        request = self.controller.import_form_data(
            self._get_request(is_accepted="yes"),
            invite_id=uuid4(),
        )
        self.assertSuccess(request, lambda r: not r.is_accepted)

    def test_render_user_id_of_requesting_user_in_resulting_response(self) -> None:
        request = self.controller.import_form_data(
            self._get_request(), invite_id=uuid4()
        )
        self.assertSuccess(request, lambda r: r.user == self.requesting_user)
