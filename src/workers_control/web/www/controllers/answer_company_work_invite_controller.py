from dataclasses import dataclass
from uuid import UUID

from workers_control.core.interactors.answer_company_work_invite import (
    AnswerCompanyWorkInviteRequest,
)
from workers_control.web.request import Request
from workers_control.web.session import Session


@dataclass(frozen=True)
class AnswerCompanyWorkInviteController:
    session: Session

    def import_form_data(
        self, request: Request, invite_id: UUID
    ) -> AnswerCompanyWorkInviteRequest | None:
        requesting_user = self.session.get_current_user()
        if requesting_user is None:
            return None
        return AnswerCompanyWorkInviteRequest(
            is_accepted=request.get_form("is_accepted") == "true",
            invite_id=invite_id,
            user=requesting_user,
        )
