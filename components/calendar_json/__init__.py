import esphome.codegen as cg
from esphome.components import esp32
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_TIMEOUT

CODEOWNERS = ["@nnmalex"]

# http_request configures the TLS sdkconfig the fetcher shares (certificate
# bundle, or insecure mode when verify_ssl is false), so keep the two
# verify_ssl settings in step.
DEPENDENCIES = ["http_request"]

CONF_FETCHER = "fetcher"
CONF_VERIFY_SSL = "verify_ssl"
CONF_SETTINGS = "settings"
CONF_FIELDS = "fields"
CONF_GROUP = "group"
CONF_LABEL = "label"
CONF_HELP = "help"
CONF_BASE_URL = "base_url"
CONF_TOKEN = "token"
CONF_WEB_SERVER_BASE_ID = "web_server_base_id"
CONF_TITLE = "title"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_DOMAIN = "domain"
CONF_UNIT_OF_MEASUREMENT = "unit_of_measurement"
CONF_TEXT = "text"
CONF_NUMBER = "number"
CONF_SELECT = "select"
CONF_SWITCH = "switch"
CONF_STRING = "string"
CONF_MAX_LENGTH = "max_length"
CONF_PLACEHOLDER = "placeholder"
CONF_ONLY_FOR = "only_for"
CONF_FIELD = "field"
CONF_ON_STRING = "on_string"
CONF_OPTIONS = "options"
CONF_DEFAULT = "default"

ENTITY_KINDS = (CONF_TEXT, CONF_NUMBER, CONF_SELECT, CONF_SWITCH)


def AUTO_LOAD(config):
    # The settings page needs the shared HTTP server; only pull it in when used.
    if config.get(CONF_SETTINGS):
        return ["web_server_base", "socket"]
    return []


esp32_dash_ns = cg.global_ns.namespace("esp32_dash")
HttpWorker = esp32_dash_ns.class_("HttpWorker", cg.Component)
SettingsPage = esp32_dash_ns.class_("SettingsPage", cg.Component)
SettingsKind = SettingsPage.enum("Kind", is_class=True)

_KIND_ENUM = {
    CONF_TEXT: SettingsKind.TEXT,
    CONF_NUMBER: SettingsKind.NUMBER,
    CONF_SELECT: SettingsKind.SELECT,
    CONF_SWITCH: SettingsKind.SWITCH,
}


def _entity_id_schema(kind):
    # Resolve the component classes lazily so calendar_json does not import
    # entity platforms a config does not use.
    module = __import__(f"esphome.components.{kind}", fromlist=["_"])
    cls = {
        CONF_TEXT: "Text",
        CONF_NUMBER: "Number",
        CONF_SELECT: "Select",
        CONF_SWITCH: "Switch",
    }[kind]
    return cv.use_id(getattr(module, cls))


def _string_option(value):
    value = cv.string_strict(value)
    # Options are stored comma-separated; 16 is StringSetting::MAX_CHARS.
    if not value or "," in value or len(value) > 16:
        raise cv.Invalid("Options must be 1 to 16 characters, without commas")
    return value


def _validate_string_field(config):
    options, domains = config[CONF_OPTIONS], config[CONF_DOMAIN]
    if options and domains:
        raise cv.Invalid("Use either options or domain, not both")
    if options and config[CONF_DEFAULT] not in options:
        raise cv.Invalid("default must be one of the options", path=[CONF_DEFAULT])
    if domains:
        config[CONF_MAX_LENGTH] = 100  # StringSetting::MAX_ENTITY_ID
    return config


# A setting with no ESPHome entity behind it (free text; a dropdown with
# `options`; an HA entity picker with `domain`): SettingsPage keeps the value in
# PSRAM and in NVS itself. An ESPHome text entity costs a few hundred bytes of
# static internal RAM, which this panel does not have to spare (see CLAUDE.md).
_STRING_FIELD_SCHEMA = cv.All(cv.Schema(
    {
        # Key used by the page, by string_value() and (hashed) by NVS: renaming
        # it resets the setting.
        cv.Required(CONF_STRING): cv.validate_id_name,
        cv.Required(CONF_GROUP): cv.string,
        cv.Required(CONF_LABEL): cv.string,
        cv.Optional(CONF_HELP, default=""): cv.string,
        cv.Optional(CONF_PLACEHOLDER, default=""): cv.string,
        # In characters; 16 is StringSetting::MAX_CHARS.
        cv.Optional(CONF_MAX_LENGTH, default=16): cv.int_range(min=1, max=16),
        # Show the row only while entity picker `field` holds one of these domains.
        cv.Optional(CONF_ONLY_FOR): cv.Schema(
            {
                cv.Required(CONF_FIELD): _entity_id_schema(CONF_TEXT),
                cv.Required(CONF_DOMAIN): cv.ensure_list(cv.string_strict),
            }
        ),
        cv.Optional(CONF_DOMAIN, default=[]): cv.ensure_list(cv.string_strict),
        cv.Optional(CONF_OPTIONS, default=[]): cv.ensure_list(_string_option),
        # Value until one is saved on the page.
        cv.Optional(CONF_DEFAULT, default=""): cv.string,
    }
), _validate_string_field)


def _field_schema(value):
    if isinstance(value, dict) and CONF_STRING in value:
        return _STRING_FIELD_SCHEMA(value)
    present = [k for k in ENTITY_KINDS if k in value] if isinstance(value, dict) else []
    if len(present) != 1:
        raise cv.Invalid(
            f"Each settings field needs exactly one of: {', '.join((*ENTITY_KINDS, CONF_STRING))}"
        )
    kind = present[0]
    schema = cv.Schema(
        {
            cv.Required(kind): _entity_id_schema(kind),
            cv.Required(CONF_GROUP): cv.string,
            cv.Required(CONF_LABEL): cv.string,
            cv.Optional(CONF_HELP, default=""): cv.string,
            # text fields are HA entity pickers: the domains offered (empty = any)
            cv.Optional(CONF_DOMAIN, default=[]): cv.ensure_list(cv.string_strict),
            cv.Optional(CONF_UNIT_OF_MEASUREMENT, default=""): cv.string,
        }
    )
    return schema(value)


SETTINGS_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(SettingsPage),
        cv.GenerateID(CONF_WEB_SERVER_BASE_ID): cv.use_id(
            cg.esphome_ns.namespace("web_server_base").class_("WebServerBase")
        ),
        cv.Required(CONF_FETCHER): cv.use_id(HttpWorker),
        # Evaluated on the main loop at fetch time: ha_base_url changes at runtime.
        cv.Required(CONF_BASE_URL): cv.returning_lambda,
        cv.Required(CONF_TOKEN): cv.returning_lambda,
        cv.Optional(CONF_TITLE, default="ESP32 Dash"): cv.string,
        cv.Optional(CONF_USERNAME, default=""): cv.string,
        cv.Optional(CONF_PASSWORD, default=""): cv.sensitive(cv.string),
        # Runs on the main loop with `key` after a `string:` field was changed.
        cv.Optional(CONF_ON_STRING): cv.lambda_,
        cv.Required(CONF_FIELDS): cv.ensure_list(_field_schema),
    }
).extend(cv.COMPONENT_SCHEMA)


def _consume_settings_sockets(config):
    # Browser connections to the page (page load, state, entity polling and saves
    # can overlap). The listening socket is registered by web_server_base.
    from esphome.components import socket

    socket.consume_sockets(3, "calendar_json.settings")(config)
    return config

CONFIG_SCHEMA = cv.Schema(
    {
        # Background HTTP worker for the calendar and forecast fetches: runs
        # requests off the main loop and calls back on it (see http_worker.h).
        cv.Optional(CONF_FETCHER): cv.Schema(
            {
                cv.GenerateID(): cv.declare_id(HttpWorker),
                cv.Optional(CONF_VERIFY_SSL, default=True): cv.boolean,
                # Per socket operation. Generous because a slow fetch no longer
                # blocks anything: most of a calendar fetch is HA waiting on the
                # upstream provider before it sends headers.
                cv.Optional(
                    CONF_TIMEOUT, default="20s"
                ): cv.positive_time_period_milliseconds,
            }
        ).extend(cv.COMPONENT_SCHEMA),
        # Device-hosted settings page (see settings_page.h).
        cv.Optional(CONF_SETTINGS): cv.All(SETTINGS_SCHEMA, _consume_settings_sockets),
    }
)


async def to_code(config):
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/calendar_json.h"')
    )
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/weather_icons.h"')
    )
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/http_worker.h"')
    )
    # Climate page state, kept in PSRAM rather than in static globals (see
    # climate_state.h for why static internal RAM is the scarce resource).
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/climate_state.h"')
    )
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/tile_classes.h"')
    )
    # Memory diagnostics (alloc_diag.h): start recording failed allocations
    # early in setup(); device.yaml logs the report on API connect.
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/alloc_diag.h"')
    )
    cg.add(cg.RawExpression("esp32_dash::alloc_diag::install()"))

    if fetcher := config.get(CONF_FETCHER):
        var = cg.new_Pvariable(fetcher[CONF_ID])
        await cg.register_component(var, fetcher)
        cg.add(var.set_verify_ssl(fetcher[CONF_VERIFY_SSL]))
        cg.add(var.set_timeout(fetcher[CONF_TIMEOUT]))
        esp32.include_builtin_idf_component("esp_http_client")

    if settings := config.get(CONF_SETTINGS):
        await _settings_to_code(settings)


async def _settings_to_code(config):
    cg.add_define("USE_ESP32_DASH_SETTINGS")
    cg.add_global(
        cg.RawStatement('#include "esphome/components/calendar_json/settings_page.h"')
    )
    base = await cg.get_variable(config[CONF_WEB_SERVER_BASE_ID])
    var = cg.new_Pvariable(config[CONF_ID], base)
    await cg.register_component(var, config)
    cg.add(var.set_fetcher(await cg.get_variable(config[CONF_FETCHER])))
    cg.add(
        var.set_base_url(
            await cg.process_lambda(config[CONF_BASE_URL], [], return_type=cg.std_string)
        )
    )
    cg.add(
        var.set_token(
            await cg.process_lambda(config[CONF_TOKEN], [], return_type=cg.std_string)
        )
    )
    cg.add(var.set_title(config[CONF_TITLE]))
    cg.add(var.set_credentials(config[CONF_USERNAME], config[CONF_PASSWORD]))

    if on_string := config.get(CONF_ON_STRING):
        cg.add(
            var.set_on_string(
                await cg.process_lambda(
                    on_string,
                    [(cg.const_char_ptr, "key")],
                    capture="",  # stored as a plain function pointer
                    return_type=cg.void,
                )
            )
        )

    for field in config[CONF_FIELDS]:
        if CONF_STRING in field:
            only_for = field.get(CONF_ONLY_FOR)
            cg.add(
                var.add_string_field(
                    field[CONF_STRING],
                    field[CONF_GROUP],
                    field[CONF_LABEL],
                    field[CONF_HELP],
                    field[CONF_PLACEHOLDER],
                    field[CONF_MAX_LENGTH],
                    str(only_for[CONF_FIELD].id) if only_for else "",
                    ",".join(only_for[CONF_DOMAIN]) if only_for else "",
                    ",".join(field[CONF_DOMAIN]),
                    ",".join(field[CONF_OPTIONS]),
                    field[CONF_DEFAULT],
                )
            )
            continue
        kind = next(k for k in ENTITY_KINDS if k in field)
        entity = await cg.get_variable(field[kind])
        cg.add(
            var.add_field(
                str(field[kind].id),
                field[CONF_GROUP],
                field[CONF_LABEL],
                field[CONF_HELP],
                ",".join(field[CONF_DOMAIN]),
                field[CONF_UNIT_OF_MEASUREMENT],
                _KIND_ENUM[kind],
                cg.RawExpression(f"static_cast<void *>({entity})"),
            )
        )
