"""Exception types for wifi-cli."""


class WifiCliError(Exception):
    """Base error."""


class AuthRequired(WifiCliError):
    """The router rejected the request because the session is missing/expired."""


class RouterError(WifiCliError):
    """The router returned an error response."""


class ActionError(WifiCliError):
    """Invalid or refused CLI action."""
