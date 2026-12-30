from dataclasses import dataclass, field


@dataclass
class ConfigOption:
    name: str
    converts_to_types: tuple[type, ...]
    default: str | None
    description_paragraphs: list[str] = field(default_factory=list)
    example: str = ""

    def __hash__(self) -> int:
        return hash(self.name)


CONFIG_OPTIONS = [
    ConfigOption(
        name="DEFAULT_USER_TIMEZONE",
        converts_to_types=(str,),
        description_paragraphs=[
            "The default timezone for users. This must be a valid timezone string as found in the tz database."
        ],
        example='DEFAULT_USER_TIMEZONE = "Europe/Berlin"',
        default='"UTC"',
    ),
    ConfigOption(
        name="AUTO_MIGRATE",
        converts_to_types=(bool,),
        description_paragraphs=[
            "Upgrade the database schema if changes are detected on startup. If auto migration is not activated, you need to run database migrations manually."
        ],
        example="AUTO_MIGRATE = True",
        default="False",
    ),
    ConfigOption(
        name="FORCE_HTTPS",
        converts_to_types=(bool,),
        description_paragraphs=[
            "This option controls whether the application will allow unsecure HTTP trafic or force a redirect to an HTTPS address.",
            "If enabled, the application also sends the Strict-Transport-Security header and restricts the session cookie to HTTPS. Disable it only if the application has to be reachable over plain HTTP, e.g. on a local network without TLS.",
        ],
        example="FORCE_HTTPS = False",
        default="True",
    ),
    ConfigOption(
        name="MAIL_SERVER",
        converts_to_types=(str,),
        description_paragraphs=[
            "The hostname of the SMTP server used for sending emails."
        ],
        default=None,
    ),
    ConfigOption(
        name="MAIL_PORT",
        converts_to_types=(int,),
        description_paragraphs=[
            "The port number of the SMTP server used for sending emails."
        ],
        default="587",
    ),
    ConfigOption(
        name="MAIL_USERNAME",
        converts_to_types=(str,),
        description_paragraphs=[
            "The username used to authenticate with the SMTP server."
        ],
        default=None,
    ),
    ConfigOption(
        name="MAIL_PASSWORD",
        converts_to_types=(str,),
        description_paragraphs=[
            "The password used to authenticate with the SMTP server."
        ],
        default=None,
    ),
    ConfigOption(
        name="MAIL_DEFAULT_SENDER",
        converts_to_types=(str,),
        description_paragraphs=["The sender address used for outgoing emails."],
        default=None,
    ),
    ConfigOption(
        name="MAIL_ADMIN",
        converts_to_types=(str,),
        description_paragraphs=[
            "The email address of the administrator for the application. Users may use this email address to contact the administrator."
        ],
        default=None,
    ),
    ConfigOption(
        name="MAIL_ENCRYPTION_TYPE",
        converts_to_types=(str,),
        description_paragraphs=[
            "Which encryption should be used when connecting to the SMTP server. Must be either 'tls' or 'ssl'."
        ],
        default="tls",
    ),
    ConfigOption(
        name="SECRET_KEY",
        converts_to_types=(str,),
        description_paragraphs=[
            "A long, random secret value used by the application to cryptographically sign user sessions and security-relevant tokens such as password-reset and email-confirmation links. Setting this option is obligatory. Keep it secret; if it leaks, rotate it."
        ],
        default=None,
    ),
    ConfigOption(
        name="SECURITY_PASSWORD_SALT",
        converts_to_types=(str,),
        description_paragraphs=[
            "A secret value used together with ``SECRET_KEY`` to sign security tokens (password-reset and email-confirmation links). Despite its name, it is not used to hash user passwords. Changing or losing it invalidates any tokens that have already been issued but not yet redeemed; it does not affect stored passwords."
        ],
        default=None,
    ),
    ConfigOption(
        name="SERVER_NAME",
        converts_to_types=(str,),
        description_paragraphs=[
            "This variable tells the application how it is addressed. This is important to generate links in emails it sends out."
        ],
        example='SERVER_NAME = "workers-control.cp.org"',
        default=None,
    ),
    ConfigOption(
        name="SQLALCHEMY_DATABASE_URI",
        converts_to_types=(str,),
        description_paragraphs=[
            "The address of the database used for persistence. The application has been tested with PostgreSQL and SQLite databases.",
            "For PostgreSQL, install the Python package ``psycopg`` and name it as the driver in the address, as in the example.",
        ],
        default='"sqlite:////tmp/workers_control.db"',
        example='SQLALCHEMY_DATABASE_URI = "postgresql+psycopg:///my_data"',
    ),
    ConfigOption(
        name="ALLOWED_OVERDRAW_MEMBER",
        converts_to_types=(int, str),
        description_paragraphs=[
            "The maximum allowed overdraw limit for members in hours (integer). Set to ``unlimited`` to allow unlimited overdraw."
        ],
        default="0",
    ),
    ConfigOption(
        name="ACCEPTABLE_RELATIVE_ACCOUNT_DEVIATION",
        converts_to_types=(int,),
        description_paragraphs=[
            'This integer defines the "relative deviation" from the ideal account balance of zero that is still deemed acceptable, expressed in percent and calculated relative to the expected transfer value of this account.',
            "Example: Company XY has an absolute deviation of minus 1000 hours on its account for means of production (PRD account). Because it has filed plans with total costs for means of production of 10000 hours (=the sum of expected transfer value), its relative deviation is 10%.",
            "Unacceptable high deviations might get labeled as such or highlighted by the application.",
        ],
        default="33",
    ),
    ConfigOption(
        name="PAYOUT_FACTOR_CALCULATION_WINDOW",
        converts_to_types=(int,),
        description_paragraphs=[
            "A time window in days, over which the payout factor is calculated.",
            "Must be an integer larger than zero.",
        ],
        default="180",
    ),
    ConfigOption(
        name="ALEMBIC_CONFIG",
        converts_to_types=(str,),
        description_paragraphs=[
            "Path to a custom alembic configuration file. Alembic is used to manage database migrations. See the Alembic documentation for details.",
            "If not set, the bundled ``alembic.ini`` from the installed package is used.",
        ],
        example='ALEMBIC_CONFIG = "/some/path/to/alembic.ini"',
        default="<path to bundled alembic.ini>",
    ),
]
