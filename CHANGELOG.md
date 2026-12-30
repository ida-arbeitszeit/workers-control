# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.1] - 2026-12-30

### Added

- A "Delete account" button on the user account page. It leads to a page explaining that deleting accounts is not possible yet, but that name and email address can already be changed. (#1610)

### Changed

- The "All companies" page shows since when each company is registered instead of its email address. (#1612)
- The app is now tested with the packages of NixOS 26.11 instead of NixOS 26.05. It raises the required minimum versions of several packages. (#1608)
- The app now uses version 3 of the PostgreSQL driver. If you host the app with PostgreSQL, install the Python package `psycopg` instead of `psycopg2`, and write `postgresql+psycopg://` instead of `postgresql://` in `SQLALCHEMY_DATABASE_URI`.
- When a worker is removed from a company, the worker and the company now each receive their own email. Before, both were recipients of the same email and could see each other's address. Includes a database migration. (#1615)
- If you use your own `MAIL_SENDER_PLUGIN`, its `send_message` method now receives a single email address as `recipient` instead of a list. (#1615)
- Update dependencies.

### Fixed

- On the offers page, the second and later pages no longer leave out basic services when no search was submitted. Before, these pages could be empty. (#1611)
- Clicking "Register" twice on a consumption form no longer registers the consumption twice. (#1618)
- Clicking "Register" twice when registering hours worked no longer registers the hours twice. (#1621)

### Security

- Links from other websites can no longer sign users out. Opening a login or signup page, or a page meant for another kind of account, no longer ends the current session. Only the "Sign out" button signs users out. (#1614)
- Opening a company's confirmation link no longer logs that company in. (#1622)

## [0.3.0] - 2026-11-28

### Added

- The app can be installed on smartphones and computers. The help page explains how.
  Browsers offer the installation only when the app is served over HTTPS. (#1597)
- The hosting documentation now recommends that the reverse proxy compresses pages, stylesheets and scripts. (#1598)
- A copy-to-clipboard-button for the account ID on the user account page. (#1600)
- In the installed app, the plan details, company summary and collaboration summary pages show a back button when there is a previous page to go back to. (#1603)

### Changed

- Logged in users are now redirected to their dashboard instead of the default landing page. (#1596)
- Companies now accept or decline incoming collaboration requests on a separate page that shows the plan and the collaboration. (#1602)
- Translation files now name only the source file of each text, not the line number, and list texts in alphabetical order. Changes to translations are now easier to review. (#1604)
- Update dependencies. (#1605)

### Removed

- The "My plans" page of companies no longer shows prices and costs. (#1599)

## [0.2.11] - 2026-11-19

### Changed

- The navigation bar is now a compact header that needs no burger menu on mobile devices. Navigation items are now icon buttons. (#1572)
- Improve breadcrumbs for collaboration pages, plan details page, company summary page and company account page. (#1587)
- Update dependencies. (#1593)

### Removed

- Companies can no longer hide expired plans from their list of plans. Plans that were hidden before are shown again. (#1592)

### Fixed

- The request collaboration form is usable on small screens again. Its fields are
  stacked vertically instead of being squeezed into a single row. (#1575)
- Rejected requests no longer stay in memory until the server process restarts. Each one kept request data, so memory use grew with every rejection. (#1557)
- Harden CSP. The CSP headers emitted by the app no longer allow
  <base>, <object> and <embed> elements. Forms are only allowed to
  post to the original app URI. (#1562)
- Emails that could not be delivered could stop all later emails from being sent.
  The email worker now sends new emails before those that have failed. (#1565)
- The email worker no longer gets stuck after a database error or when the SMTP server stops responding.
  SMTP connections now time out after 30 seconds. (#1565)
- On PostgreSQL, accepting a collaboration request failed with a database error. (#1568)
- Notifications for users do not overlap app content anymore. (#1569)
- Flash messages on the email confirmation pages were always German. They are
  now translated like the rest of the interface. (#1573)
- Submitting the signup form while logged in created another account.
  Logged-in members and companies are now redirected to their dashboard instead. (#1560)

## [0.2.10] - 2026-10-31

### Changed

- Remove the dependency on Flask-WTF, of which the app only used the CSRF protection.
  The app now rejects form submissions from other sites based on the `Sec-Fetch-Site` and `Origin`
  headers that browsers send, so forms no longer carry a CSRF token.
  A reverse proxy in front of the app must pass on the browser's `Host` header. (#1552)
- Remove gunicorn and twine from the development dependencies.
  Nothing used gunicorn anymore, and the PyPI publishing workflow installs twine itself. (#1553)
- Remove the dependency on email-validator. (#1554)
- The `invite-accountant` CLI command rejects invalid email addresses. (#1554)

### Fixed

- Submitting a form that had been open for more than an hour failed with "400 Bad Request",
  because its CSRF token had expired. (#1552)
- Changing the email address no longer accepts text such as `a<b@example.org>` or
  `a@example.org,b@example.org`, for which emails went to other recipients than the stored address. (#1554)

## [0.2.9] - 2026-10-24

### Changed

- More runtime dependencies are declared in the package metadata. (#1549)
- The dependencies in the package metadata have minimum versions only, instead of exact versions. Newer releases of a dependency no longer require a new release of the app. (#1549)
- Update dependencies. (#1550)

## [0.2.8] - 2026-10-21

### Changed

- Remove the dependency on Flask-Login, which has not been released since 2023.
  The logged-in user is now stored directly in Flask's session cookie. (#1543)
- Remove the dependency on Flask-Babel, which has not been released since 2023.
  Translations are now loaded with Python's built-in `gettext` module. (#1544)
- Remove the dependency on Flask-Talisman, which has not been released since 2023.
  The app now redirects to HTTPS and sets its security headers itself. (#1545)
- Remove the dependency on flask-profiler, whose fork is no longer maintained.
  The development server no longer shows response times at `/profiling`. (#1546)
- The `invite-accountant` CLI command sends the invitation in English instead of always in German.
  Another configured language can be selected with `--language`, e.g. `--language de`. (#1544)

### Fixed

- "Remember login?" had no effect: users were logged out whenever they closed their browser.
  A remembered login now lasts 31 days after the last visit. (#1543)
- The message asking users to log in before viewing a page was always shown in English. (#1543)
- Logging in failed on instances served over plain HTTP with `FORCE_HTTPS = False`,
  because the session cookie was always restricted to HTTPS. `FORCE_HTTPS` now controls
  the HTTPS redirect, the session cookie's `Secure` flag and the Strict-Transport-Security header together. (#1547)

### Security

- The Content Security Policy no longer allows inline scripts and styles,
  and forbids embedding the app in frames on other sites. (#1547)

## [0.2.7] - 2026-10-06

### Changed

- Replace the ida logo with the Workers Control logo in the favicon and show the logo on the start page. (#1540)

### Fixed

- `requirements-dev.txt` did not apply the pins from `constraints.txt`, because pip ignores a `-c` option that shares a line with a requirement. (#1541)

## [0.2.6] - 2026-09-13

### Changed

- Rename "cooperation" to "collaboration" throughout the app: the user interface,
  the URLs, the code and the database schema. (#1535)
- Treat Sphinx warnings as errors and build the documentation as part of `run-checks`. (#1536)
- Update GitHub Actions. (#1534)
- Update dependencies. (#1538)

### Fixed

- The Read the Docs build had been failing since `requirements.txt` was removed, because `docs/requirements.txt` still referenced it. (#1537)

## [0.2.5] - 2026-08-08

### Added

- Two tiles on the global statistics page showing the labour hours currently planned in the public and in the productive sector. (#1530)

### Changed

- Label the x axis of the payout factor (FIC) details plot by month instead of by day. (#1526)
- Add public and productive plans to the legend of the payout factor (FIC) details plot and remove the redundant basic services label, whose information the legend's star entry already conveys. (#1527, #1528)
- Show whole numbers on the y axis of the global plans plot. (#1530)
- Improve the descriptions on the global statistics page and remove a redundant text box. (#1529, #1530)
- Update dependencies. (#1532)
- Update translations. (#1531)

### Removed

- The redundant `requirements.txt`; the runtime dependencies are declared in `pyproject.toml`. (#1521)

### Fixed

- The accept- and deny-cooperation presenters always showed the same warning message, regardless of the actual outcome. (#1524)
- Plots now label their time axis in the user's timezone instead of UTC, so a plot and the table next to it no longer show the same transfer on different days. Plan dates in the "My plans" view are shown in the user's timezone as well. (#1525, #1526)
- The per-module mypy overrides used bare module names without a `.*` suffix and therefore never matched, leaving `disallow_untyped_defs` unenforced. The previously hidden missing annotations have been added. (#1521)

## [0.2.4] - 2026-07-21

### Changed

- Unify the three role-specific plan details pages (member, company, accountant) into a single plan details page at `/user/plan_details/<id>`, accessible to all authenticated users. (#1508, #1517)
- Move the request-cooperation and end-cooperation actions from the company plan details page to the "My cooperations" page. (#1513, #1515)
- Remove the private- and productive-consumption actions from the plan details page. No functionality is lost: consumption is still registered via the offers query and the dedicated consumption routes. (#1509, #1510)
- Update dependencies. (#1519)

## [0.2.3] - 2026-06-07

### Changed

- Accountants now review a plan from a dedicated page instead of approving or rejecting it directly in the list of plans to be reviewed. (#1502)
- Replace the `PlanReview` model with a `PlanRejection` record that is created only when a plan is rejected, mirroring plan approval. (#1501)
- Improve the accessibility of the navigation bar: the burger menu keeps its `aria-expanded` state in sync and closes on outside clicks or navigation. (#1503)
- Update the supported Python versions: drop 3.12 and add 3.14. (#1504)

### Fixed

- Add missing parent navbar elements for the private consumption details, create basic service, and remove worker pages. (#1503)
- Avoid attempting to drop a non-existent transaction table during a database migration. (#1500)

## [0.2.2] - 2026-05-30

### Changed

- Automate publishing to PyPI. (#1496)

### Fixed

- Fix a foreign key violation that could occur when changing a user's email address. (#1495)

## [0.2.1] - 2026-05-26

### Added

- Functionality for members, companies and accountants to change their name. (#1492)
- The provider's email address is now shown in the basic service detail view. (#1481)

### Changed

- Emails are now sent through a transactional outbox, so they are only dispatched after the database transaction has committed. (#1484, #1485, #1486, #1487)
- Refactor member and company request handlers into separate view classes. (#1488, #1489)
- Improve documentation for the `SECRET_KEY` and `SECURITY_PASSWORD_SALT` settings. (#1490)
- Verify documentation generation as part of the `run-checks` script. (#1491)
- Update dependencies.
- Update translations.

## [0.2.0] - 2026-05-06

### Added

- Private consumption of basic services for members. (#1446, #1449)
- Productive consumption of basic services for companies, including a consumption details view. (#1453, #1456, #1457, #1459, #1461)
- New transfer types for private and productive consumption of basic services. (#1431)
- Listing of consumed basic services in the member consumption list, with a new consumption details view. (#1451)
- Consumption link on the "all plans" list, allowing members and companies to consume products directly from there. A colored tag signals to companies that a plan is their own. (#1434)
- Plan preview on the member private consumption form, mirroring the existing company flow. (#1433)
- Deduction of the contribution to public plans on basic-service consumption. (#1466)
- Inclusion of consumed basic services in the payout factor (FIC) calculation. (#1468)
- Basic service consumptions are now shown in the FIC details view. (#1470)
- Functionality for workers to deactivate their basic service offers. (#1473, #1474)
- Counter for basic services on the global statistics page. (#1478)
- User name in the user account info. (#1460)

### Changed

- Unify "query plans" and "query basic services" into a single "Search offers" workflow accessible from member and company dashboards. (#1443, #1444)
- Move the "create new plan" button from the company dashboard to the "My plans" view. (#1438)
- Move the "register hours worked" button from the company dashboard to the "registered hours worked" view, and improve related redirections and navigation bar. (#1439)
- Improve developer documentation on core concepts. (#1476)
- Update translations. (#1448, #1475)

### Removed

- "Latest plans" panel from member and company dashboards. (#1435)
- "Latest plans" section from the start page. (#1464)
- "Private consumption" button from the member dashboard; the main entry point is now the "all plans" list. (#1436)
- "Productive consumption" button from the company dashboard; the main entry point is now the "all plans" list. (#1437)
- Duplicated information from member and company dashboards. (#1460)

### Fixed

- Nix flake checks could hang on failure when PostgreSQL was not terminated; a trap now kills it on exit. (#1430)

## [0.1.7] - 2026-04-24

### Added

- "Create basic service" functionality. (#1423)
- "Show basic service" functionality. (#1414)
- "List worker's basic services" functionality. (#1421)
- "Query basic services" functionality. (#1427)

### Removed

- Unclear graph and metrics from statistics page. (#1418)

### Fixed

- Don't force HTTPS on http dev server. (#1420)

## [0.1.6] - 2026-03-22

### Added

- Password reset functionality for members, companies and accountants. Users can request a password reset via a "Forgot password?" button on the login pages. (#1404)
- User timezone detection from the browser. Timestamps are now displayed in the user's local timezone instead of the server's timezone. (#1402)
- Documentation for inviting accountants via CLI in production. (#1398)

### Changed

- Rework accountant registration use case. Improve user feedback on invite-accountant CLI command. Display warning to users when a registration token is invalid. (#1401)
- Use SQLAlchemy's native Uuid type for UUID columns, eliminating manual UUID/string conversions in the repository layer. Includes a database migration. (#1403)
- Add bash to nix devShell as a workaround for a GitHub Copilot CLI bug. (#1400)
- Update German and Spanish translations. (#1407)

### Removed

- Back button from the start page. (#1399)

## [0.1.5] - 2026-03-10

### Added

- Web route showing details around the payout factor (FIC). Users can access the page via a link on the "Statistics" page. (#1380)
- Date and message ID headers for emails. (#1384)

### Fixed

- SQLite test database path to use temporary directory, which allows parallel test runs in the nix development environment. (#1385)
- F-strings did not get translated. They have been replaced by % substitution strings. (#1387)
- Timestamps on the x-axes of several line plots have been shown in a confusing format. Formatting has been improved. (#1378)

### Changed

- Instead of using the 3rd party package Flask-Mail, we now use our own SMTP module for submitting mails. Remove production config options MAIL_PLUGIN_MODULE, MAIL_PLUGIN_CLASS, MAIL_USE_TLS and MAIL_USE_SSL. Add new option MAIL_ENCRYPTION_TYPE which can take the values "ssl or "tls". Hosting docs have been adapted. (#1386)
- Developers run database migration via "flask db" instead of the "alembic"
command directly. In development, environment variables ALEMBIC_CONFIG and ALEMBIC_SQLALCHEMY_DATABASE_URI are not needed anymore. In production,
the formerly obligatory environment variable ALEMBIC_CONFIG is now an optional configuration option, and a default alembic configuration file for production has been added. (#1396)

## [0.1.4] - 2026-01-05

### Fixed

- Added missing logging configuration file to source distribution.

## [0.1.3] - 2026-01-05

### Added

- Public Sector Fund (PSF) transfers view. Users can access the new view via the "global statistics" page (#1374)

### Changed

- Rework logging, define loggers instead of relying primarily on root logger (#1371)
- Update dependencies and translations (#1375)

### Fixed

- Bug in Public Sector Fund (PSF) balance calculation, which has been lead to incorrect calculation of the PSF balance (#1372)

## [0.1.2] - 2025-12-30

### Changed

- Rename nix package name from "arbeitszeitapp" to "workers-control" (#1364)
- Rename occurrences of "Arbeitszeitapp" to "Workers Control app" in user facing strings and update translations (#1367)
- Rename source code variables and deployment options to "workers control" (#1366)
- Change source code folder structure from "flat" to "src" layout (#1362)
- Change default config file location to "/etc/workers-control/workers-control.py" (#1366)
- Rename folder "arbeitszeit_development" to "dev" (#1362)
- Update instructions for developers and downstream users in our developer's documentation, especially regarding changed environment variables.

### Removed

- Our rudimentary web API (#1359)

### Fixed

- Bug in code formatter that prevented formatting nix files (#1365)
- Added missing package "build" to dev dependencies for programmers using pip/venv (#1363)

## [0.1.1] - 2025-12-26

### Fixed

- Add build support files to MANIFEST.in (#1360)

## [0.1.0] - 2025-12-25

### Added

- Start versioning and using a changelog (#1358)
