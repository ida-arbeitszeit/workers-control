from dataclasses import dataclass

from flask import Response, render_template

from workers_control.core.interactors import query_companies as interactor
from workers_control.flask.flask_request import FlaskRequest
from workers_control.web.www.controllers.query_companies_controller import (
    QueryCompaniesController,
)
from workers_control.web.www.presenters.query_companies_presenter import (
    QueryCompaniesPresenter,
)

TEMPLATE_NAME = "user/query_companies.html"


@dataclass
class QueryCompaniesView:
    query_companies: interactor.QueryCompaniesInteractor
    presenter: QueryCompaniesPresenter
    controller: QueryCompaniesController
    request: FlaskRequest

    def GET(self) -> Response:
        form, interactor_request = self.controller.import_form_data(self.request)
        response = self.query_companies.execute(interactor_request)
        view_model = self.presenter.present(response)
        return Response(
            render_template(
                TEMPLATE_NAME,
                form=form,
                view_model=view_model,
                navbar_items=self.presenter.create_navbar_items(),
            )
        )
