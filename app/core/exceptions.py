"""
The cause is that NotFoundException isn't a type FastAPI knows how to map to an HTTP response,
so the client gets a generic 500. I'm adding a base AppException with its own status and one handler for it,
much like a Spring @ControllerAdvice.
"""
class AppException(Exception):
    """Base class for all business errors."""

    # HTTP status sent to the client (like Spring's @ResponseStatus).
    # Subclasses override it; 400 = "the client asked for something wrong".
    status_code: int = 400

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundException(AppException):
    status_code = 404

    def __init__(self, resource: str, resource_id: int | str):
        super().__init__(f'{resource} with id {resource_id} not found')
