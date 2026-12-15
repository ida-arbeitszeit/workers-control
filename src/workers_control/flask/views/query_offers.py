from dataclasses import dataclass

from flask import Response, render_template

from workers_control.core.interactors import query_offers as interactor
from workers_control.flask.flask_request import FlaskRequest
from workers_control.web.www.controllers.query_offers_controller import (
    QueryOffersController,
)
from workers_control.web.www.presenters.query_offers_presenter import (
    QueryOffersPresenter,
)

TEMPLATE_NAME = "user/query_offers.html"


@dataclass
class QueryOffersView:
    query_offers: interactor.QueryOffersInteractor
    presenter: QueryOffersPresenter
    controller: QueryOffersController
    request: FlaskRequest

    def GET(self) -> Response:
        form, interactor_request = self.controller.import_form_data(self.request)
        response = self.query_offers.execute(interactor_request)
        view_model = self.presenter.present(response)
        return Response(
            render_template(
                TEMPLATE_NAME,
                form=form,
                view_model=view_model,
                navbar_items=self.presenter.create_navbar_items(),
            )
        )
