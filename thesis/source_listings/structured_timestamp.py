"""CL-001 StructuredTimestamp."""
from dataclasses import dataclass
from datetime import datetime

from .errors import DomainValidationError


@dataclass(frozen=True, slots=True)
class StructuredTimestamp:
    year: int
    month: int
    day: int
    hour: int = 0
    minute: int = 0

    def isValid(self) -> bool:
        """CL-001 operation: validate calendar date and minute precision."""
        try:
            if not 1000 <= self.year <= 9999:
                return False
            datetime(self.year, self.month, self.day, self.hour, self.minute)
        except (TypeError, ValueError):
            return False
        return True

    def validate(self) -> "StructuredTimestamp":
        if not self.isValid():
            raise DomainValidationError("StructuredTimestamp is not a valid calendar minute")
        return self

    def to_record(self) -> dict:
        self.validate()
        return {"year": self.year, "month": self.month, "day": self.day,
                "hour": self.hour, "minute": self.minute}

    @classmethod
    def from_payload(cls, payload: dict) -> "StructuredTimestamp":
        return cls(payload["year"], payload["month"], payload["day"],
                   payload.get("hour", 0), payload.get("minute", 0)).validate()
