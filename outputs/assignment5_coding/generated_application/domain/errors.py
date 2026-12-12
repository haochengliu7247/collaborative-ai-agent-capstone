"""Supporting domain exceptions; these are not new business classes."""


class DomainValidationError(ValueError):
    """Raised when a class-diagram invariant is violated before persistence."""


class DomainStateError(RuntimeError):
    """Raised when an operation is not permitted in the current domain state."""
