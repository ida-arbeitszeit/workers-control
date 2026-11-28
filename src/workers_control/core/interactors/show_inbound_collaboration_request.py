from dataclasses import dataclass
from uuid import UUID

from workers_control.core.repositories import DatabaseGateway


@dataclass
class Request:
    collaboration_id: UUID
    plan_id: UUID


@dataclass
class Response:
    collaboration_id: UUID
    collaboration_name: str
    plan_id: UUID
    plan_product_name: str


@dataclass
class ShowInboundCollaborationRequestInteractor:
    database_gateway: DatabaseGateway

    def show(self, request: Request) -> Response | None:
        plan = self.database_gateway.get_plans().with_id(request.plan_id).first()
        collaboration = (
            self.database_gateway.get_collaborations()
            .with_id(request.collaboration_id)
            .first()
        )
        if plan is None or collaboration is None:
            return None
        return Response(
            collaboration_id=collaboration.id,
            collaboration_name=collaboration.name,
            plan_id=plan.id,
            plan_product_name=plan.prd_name,
        )
