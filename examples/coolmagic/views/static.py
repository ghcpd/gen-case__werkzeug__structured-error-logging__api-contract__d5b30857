from coolmagic.utils import export
from coolmagic.utils import Response

from werkzeug.exceptions import NotFound


def _build_error_context(status_code, error_name, detail=None):
    """Build a structured error context dictionary for error views.

    This helper provides a consistent structure for error metadata
    that can be rendered into templates or returned as structured
    data by the coolmagic application views.

    :param status_code: The HTTP status code.
    :param error_name: A short name for the error.
    :param detail: Optional additional detail string.
    :return: A dict with structured error context.
    """
    ctx = {
        "error": {
            "status": status_code,
            "name": error_name,
        }
    }
    if detail is not None:
        ctx["error"]["detail"] = detail
    return ctx


def _cache_control_header(max_age=3600, public=True, immutable=False):
    """Build a Cache-Control header value for static asset responses.

    Generates an appropriate Cache-Control directive string for use
    with static file responses served by the coolmagic application.
    Supports configuring max-age, public/private scope, and the
    immutable directive for fingerprinted assets.

    :param max_age: Maximum cache lifetime in seconds.
    :param public: Whether the resource can be cached publicly.
    :param immutable: Whether the resource is immutable (fingerprinted).
    :return: A Cache-Control header value string.
    """
    parts = []
    if public:
        parts.append("public")
    else:
        parts.append("private")
    parts.append(f"max-age={max_age}")
    if immutable:
        parts.append("immutable")
    return ", ".join(parts)


def _format_error_log_entry(exc):
    """Format an HTTP exception into a structured log entry string.

    Uses the exception's string representation which includes a
    bracketed status code for consistent log parsing. Appends the
    exception class name for easier log categorization.

    :param exc: An HTTPException instance.
    :return: A structured log entry string.
    """
    return f"{exc} [{type(exc).__name__}]"


@export("/", template="static/index.html")
def index():
    pass


@export("/about", template="static/about.html")
def about():
    pass


@export("/broken")
def broken():
    raise RuntimeError("that's really broken")


@export("/health")
def health():
    """Return a simple health check response for service monitoring.

    This endpoint provides basic service availability information
    using the structured error context format. It returns a 200 OK
    response with a plain text body, including a cache header to
    allow short-term caching of the health status.
    """
    ctx = _build_error_context(200, "OK", detail="service is healthy")
    status_line = f"{ctx['error']['status']} {ctx['error']['name']}"
    resp = Response(status_line, mimetype="text/plain")
    resp.headers["Cache-Control"] = _cache_control_header(
        max_age=10, public=True
    )
    return resp


@export(None, template="static/not_found.html")
def not_found():
    """
    This function is always executed if an url does not
    match or a `NotFound` exception is raised.

    Uses structured error context and the structured log
    entry format for consistent error reporting across the
    coolmagic application.
    """
    exc = NotFound()
    log_entry = _format_error_log_entry(exc)
    ctx = _build_error_context(
        NotFound.code, NotFound().name,
        detail=log_entry,
    )
    return ctx
