from dataclasses import dataclass

from flask import render_template

from workers_control.core.interactors.show_inbound_collaboration_request import (
    ShowInboundCollaborationRequestInteractor,
)
from workers_control.flask import types
from workers_control.flask.flask_request import FlaskRequest
from workers_control.flask.views.http_error_view import http_404
from workers_control.web.www.controllers.show_inbound_collaboration_request_controller import (
    ShowInboundCollaborationRequestController,
)
from workers_control.web.www.presenters.show_inbound_collaboration_request_presenter import (
    ShowInboundCollaborationRequestPresenter,
)

TEMPLATE = "company/show_inbound_collaboration_request.html"


@dataclass
class ShowInboundCollaborationRequestView:
    controller: ShowInboundCollaborationRequestController
    interactor: ShowInboundCollaborationRequestInteractor
    presenter: ShowInboundCollaborationRequestPresenter

    def GET(self) -> types.Response:
        interactor_request = self.controller.create_interactor_request(FlaskRequest())
        if interactor_request is None:
            return http_404()
        interactor_response = self.interactor.show(interactor_request)
        if interactor_response is None:
            return http_404()
        view_model = self.presenter.present(interactor_response)
        return render_template(
            TEMPLATE,
            view_model=view_model,
        )
