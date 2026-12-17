"""Custom domain exceptions for PlayArena Sports Academy."""


class PlayArenaError(Exception):
    """Base exception for PlayArena business-rule violations."""


class BatchFullError(PlayArenaError):
    """Raised when attempting to enroll a student in a full or closed batch."""


class InvalidAgeError(PlayArenaError):
    """Raised when a student's date of birth violates the minimum age rule."""


class DuplicateEnrollmentError(PlayArenaError):
    """Raised when a student is already enrolled in the target batch."""
