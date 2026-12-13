from uuid import UUID

from flask import render_template

from workers_control.core.interactors.get_company_summary import (
    GetCompanySummaryInteractor,
    GetCompanySummarySuccess,
)
from workers_control.core.interactors.get_user_account_details import (
    GetUserAccountDetailsInteractor,
)
from workers_control.flask.class_based_view import as_flask_view
from workers_control.flask.types import Response
from workers_control.flask.views.change_email_address_view import ChangeEmailAddressView
from workers_control.flask.views.change_user_name_view import ChangeUserNameView
from workers_control.flask.views.collab_summary_view import CollabSummaryView
from workers_control.flask.views.get_plan_details_view import GetPlanDetailsView
from workers_control.flask.views.get_statistics_view import GetStatisticsView
from workers_control.flask.views.http_error_view import http_404
from workers_control.flask.views.list_all_collaborations_view import (
    ListAllCollaborationsView,
)
from workers_control.flask.views.list_coordinators_of_collaboration_view import (
    ListCoordinationsOfCollaborationView,
)
from workers_control.flask.views.list_transfers import ListTransfersView
from workers_control.flask.views.query_companies import QueryCompaniesView
from workers_control.flask.views.query_offers import QueryOffersView
from workers_control.flask.views.request_email_address_change_view import (
    RequestEmailAddressChangeView,
)
from workers_control.flask.views.show_a_account_details_view import (
    ShowAAccountDetailsView,
)
from workers_control.flask.views.show_basic_service_view import (
    ShowBasicServiceView,
)
from workers_control.flask.views.show_company_accounts_view import CompanyAccountsView
from workers_control.flask.views.show_p_account_details_view import (
    ShowPAccountDetailsView,
)
from workers_control.flask.views.show_payout_factor_details_view import (
    ShowPayoutFactorDetailsView,
)
from workers_control.flask.views.show_prd_account_details_view import (
    ShowPRDAccountDetailsView,
)
from workers_control.flask.views.show_psf_account_details_view import (
    ShowPSFAccountDetailsView,
)
from workers_control.flask.views.show_r_account_details_view import (
    ShowRAccountDetailsView,
)
from workers_control.web.www.controllers.user_account_details_controller import (
    UserAccountDetailsController,
)
from workers_control.web.www.presenters.delete_account_presenter import (
    DeleteAccountPresenter,
)
from workers_control.web.www.presenters.get_company_summary_presenter import (
    GetCompanySummarySuccessPresenter,
)
from workers_control.web.www.presenters.user_account_details_presenter import (
    UserAccountDetailsPresenter,
)

from .blueprint import AuthenticatedUserRoute


@AuthenticatedUserRoute("/account")
def account_details(
    controller: UserAccountDetailsController,
    interactor: GetUserAccountDetailsInteractor,
    presenter: UserAccountDetailsPresenter,
) -> Response:
    uc_request = controller.parse_web_request()
    uc_response = interactor.get_user_account_details(uc_request)
    view_model = presenter.render_user_account_details(uc_response)
    return render_template("user/account_details.html", view_model=view_model)


@AuthenticatedUserRoute("/delete-account")
def delete_account(presenter: DeleteAccountPresenter) -> Response:
    return render_template(
        "user/delete_account.html", navbar_items=presenter.create_navbar_items()
    )


@AuthenticatedUserRoute("/company_summary/<uuid:company_id>")
def company_summary(
    company_id: UUID,
    get_company_summary: GetCompanySummaryInteractor,
    presenter: GetCompanySummarySuccessPresenter,
) -> Response:
    interactor_response = get_company_summary.execute(company_id)
    if isinstance(interactor_response, GetCompanySummarySuccess):
        view_model = presenter.present(interactor_response)
        return render_template("user/company_summary.html", view_model=view_model)
    else:
        return http_404()


@AuthenticatedUserRoute("/request-email-change", methods=["GET", "POST"])
@as_flask_view()
class request_email_change(RequestEmailAddressChangeView): ...


@AuthenticatedUserRoute("/change-email/<token>", methods=["GET", "POST"])
@as_flask_view()
class change_email_address(ChangeEmailAddressView): ...


@AuthenticatedUserRoute("/change-name", methods=["GET", "POST"])
@as_flask_view()
class change_user_name(ChangeUserNameView): ...


@AuthenticatedUserRoute("/query_offers", methods=["GET"])
@as_flask_view()
class query_offers(QueryOffersView): ...


@AuthenticatedUserRoute("/query_companies", methods=["GET"])
@as_flask_view()
class query_companies(QueryCompaniesView): ...


@AuthenticatedUserRoute("/statistics")
@as_flask_view()
class statistics(GetStatisticsView): ...


@AuthenticatedUserRoute("/collaboration_summary/<uuid:collab_id>")
@as_flask_view()
class collab_summary(CollabSummaryView): ...


@AuthenticatedUserRoute(
    "/collaboration_summary/<uuid:collab_id>/coordinators", methods=["GET"]
)
@as_flask_view()
class list_coordinators_of_collaboration(ListCoordinationsOfCollaborationView): ...


@AuthenticatedUserRoute("/list_all_collaborations")
@as_flask_view()
class list_all_collaborations(ListAllCollaborationsView): ...


@AuthenticatedUserRoute("/company/<uuid:company_id>/accounts")
@as_flask_view()
class company_accounts(CompanyAccountsView): ...


@AuthenticatedUserRoute("/company/<uuid:company_id>/account_p")
@as_flask_view()
class company_account_p(ShowPAccountDetailsView): ...


@AuthenticatedUserRoute("/company/<uuid:company_id>/account_r")
@as_flask_view()
class company_account_r(ShowRAccountDetailsView): ...


@AuthenticatedUserRoute("/company/<uuid:company_id>/account_a")
@as_flask_view()
class company_account_a(ShowAAccountDetailsView): ...


@AuthenticatedUserRoute("/company/<uuid:company_id>/account_prd")
@as_flask_view()
class company_account_prd(ShowPRDAccountDetailsView): ...


@AuthenticatedUserRoute("/transfers")
@as_flask_view()
class list_transfers(ListTransfersView): ...


@AuthenticatedUserRoute("/account_psf")
@as_flask_view()
class account_psf(ShowPSFAccountDetailsView): ...


@AuthenticatedUserRoute("/show_payout_factor_details")
@as_flask_view()
class show_payout_factor_details(ShowPayoutFactorDetailsView): ...


@AuthenticatedUserRoute("/basic_service/<uuid:basic_service_id>")
@as_flask_view()
class show_basic_service(ShowBasicServiceView): ...


@AuthenticatedUserRoute("/plan_details/<uuid:plan_id>")
@as_flask_view()
class plan_details(GetPlanDetailsView): ...
