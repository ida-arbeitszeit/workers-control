from dataclasses import dataclass
from uuid import UUID

from workers_control.core.interactors.show_inbound_collaboration_request import (
    Request as InteractorRequest,
)
from workers_control.web.request import Request


@dataclass
class ShowInboundCollaborationRequestController:
    def create_interactor_request(self, request: Request) -> InteractorRequest | None:
        collaboration_id = self._parse_uuid_from_query_string(
            request, "collaboration_id"
        )
        plan_id = self._parse_uuid_from_query_string(request, "plan_id")
        if collaboration_id is None or plan_id is None:
            return None
        return InteractorRequest(plan_id=plan_id, collaboration_id=collaboration_id)

    def _parse_uuid_from_query_string(self, request: Request, key: str) -> UUID | None:
        text = request.query_string().get_last_value(key)
        if text is None:
            return None
        try:
            return UUID(text)
        except ValueError:
            return None
