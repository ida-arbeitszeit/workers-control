from dataclasses import dataclass
from uuid import uuid4

from flask import Response as FlaskResponse
from flask import redirect, render_template

from workers_control.core.interactors import list_workers
from workers_control.core.interactors.register_hours_worked import (
    RegisterHoursWorkedInteractor,
)
from workers_control.db import commit_changes, retry_once_on_integrity_error
from workers_control.flask.flask_request import FlaskRequest
from workers_control.flask.flask_session import FlaskSession
from workers_control.flask.types import Response
from workers_control.web.www.controllers.register_hours_worked_controller import (
    ControllerRejection,
    RegisterHoursWorkedController,
)
from workers_control.web.www.presenters.register_hours_worked_presenter import (
    RegisterHoursWorkedPresenter,
)


@dataclass
class RegisterHoursWorkedView:
    register_hours_worked: RegisterHoursWorkedInteractor
    controller: RegisterHoursWorkedController
    presenter: RegisterHoursWorkedPresenter
    list_workers: list_workers.ListWorkersInteractor
    flask_session: FlaskSession

    def GET(self) -> Response:
        return self.create_response(status=200)

    @retry_once_on_integrity_error
    @commit_changes
    def POST(self) -> Response:
        controller_response = self.controller.create_interactor_request(FlaskRequest())
        if isinstance(controller_response, ControllerRejection):
            self.presenter.present_controller_warnings(controller_response)
            return self.create_response(status=400)
        else:
            interactor_response = self.register_hours_worked.execute(
                controller_response
            )
            view_model = self.presenter.present_interactor_response(interactor_response)
            if view_model.redirect_url is not None:
                return redirect(view_model.redirect_url)
            return self.create_response(status=view_model.status_code)

    def create_response(self, status: int) -> Response:
        current_user = self.flask_session.get_current_user()
        assert current_user
        workers_list = self.list_workers.execute(
            list_workers.Request(company=current_user)
        )
        return FlaskResponse(
            render_template(
                "company/register_hours_worked.html",
                workers_list=workers_list.workers,
                registered_hours_worked_id=str(uuid4()),
                navbar_items=self.presenter.create_navbar_items(),
            ),
            status=status,
        )
