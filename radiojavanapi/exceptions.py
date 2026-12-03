class ClientError(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

class ClientLoginRequired(ClientError):
    pass

class SessionExpired(ClientError):
    """Raised when a stored session is no longer accepted by RadioJavan."""
    pass

class ClientJSONDecodeError(ClientError):
    pass

class ClientConnectionError(ClientError):
    pass

class ClientTimeoutError(ClientConnectionError):
    """Raised when the upstream request exceeds the configured timeout."""
    pass

class BrowseError(ClientError):
    """Raised when a browse listing cannot be read safely."""
    pass

class BrowsePaginationError(BrowseError):
    """Raised when a browse listing exceeds the allowed page count."""
    pass

class BrowseResponseError(BrowseError):
    """Raised when a browse endpoint returns something other than a JSON list."""
    pass

class PrivateError(ClientError):
    """For Private API"""

class BadCredentials(PrivateError):
    pass

class InvalidName(PrivateError):
    pass

class LongString(PrivateError):
    pass

class EmailExists(PrivateError):
    pass

class UsernameExists(PrivateError):
    pass

class DuplicateName(PrivateError):
    pass

class InvalidMediaId(PrivateError):
    pass

class InvalidEmail(PrivateError):
    pass

class DuplicatePassword(PrivateError):
    pass
    
class UnknownError(PrivateError):
    pass

