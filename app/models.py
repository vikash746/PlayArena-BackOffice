"""Object-oriented domain models for PlayArena Sports Academy (Question 2, Part D)."""

from abc import ABC, abstractmethod
from datetime import date, datetime
import sqlite3

from .exceptions import InvalidAgeError

MIN_AGE = 5
ADULT_AGE = 18
MIN_CAPACITY = 5
MAX_CAPACITY = 30
VALID_BATCH_STATUSES = ("Open", "Full", "Closed")
VALID_ENROLLMENT_STATUSES = ("Active", "Completed", "Cancelled")
VALID_PAYMENT_MODES = ("Cash", "UPI", "Card")


def _require_text(value: object, field_name: str) -> str:
    """Validate that value is a non-empty string and return it stripped."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value.strip()


def _validate_email(value: object, field_name: str = "email") -> str:
    """Validate basic email structure."""
    email = _require_text(value, field_name)
    if " " in email or "@" not in email:
        raise ValueError(f"{field_name} must be a valid email address.")
    local_part, _, domain_part = email.partition("@")
    if not local_part or "." not in domain_part:
        raise ValueError(f"{field_name} must be a valid email address.")
    return email


def _validate_phone(value: object, field_name: str = "phone") -> str:
    """Validate that phone is a string of exactly 10 numeric digits."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a 10-digit string.")
    cleaned = value.strip()
    if len(cleaned) != 10 or not cleaned.isdigit():
        raise ValueError(f"{field_name} must contain exactly 10 digits.")
    return cleaned


def _parse_iso_date(value: object, field_name: str) -> date:
    """Parse an ISO-8601 date string (YYYY-MM-DD) or date object into a date."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(
                f"{field_name} must be a valid ISO date (YYYY-MM-DD)."
            ) from exc
    raise ValueError(f"{field_name} must be a date or ISO date string (YYYY-MM-DD).")


def _require_positive_int(value: object, field_name: str) -> int:
    """Validate that value is an integer strictly greater than 0 (excluding bool)."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")
    return value


def _require_optional_id(value: object, field_name: str) -> int | None:
    """Validate an optional database primary-key identifier."""
    if value is None:
        return None
    return _require_positive_int(value, field_name)


def _require_positive_float(value: object, field_name: str) -> float:
    """Validate that value is a number strictly greater than 0."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ValueError(f"{field_name} must be greater than 0.")
    return float(value)


def _row_to_dict(row: sqlite3.Row | dict) -> dict:
    """Convert sqlite3.Row or dictionary-like row into a plain dictionary."""
    if isinstance(row, dict):
        return row
    if isinstance(row, sqlite3.Row) or hasattr(row, "keys"):
        return {key: row[key] for key in row.keys()}
    raise TypeError("row must be a sqlite3.Row or a dictionary-like mapping.")


def _calculate_age(date_of_birth: date, on_date: date | None = None) -> int:
    """Return full years elapsed between date_of_birth and on_date (default today)."""
    ref = on_date or date.today()
    return ref.year - date_of_birth.year - (
        (ref.month, ref.day) < (date_of_birth.month, date_of_birth.day)
    )


class Reportable(ABC):
    """Interface-style abstract base class for entities that produce reports."""

    @abstractmethod
    def generate_report(self) -> str:
        """Return a formatted text summary report for this object."""


class Person(ABC):
    """Abstract base class representing a person in the academy."""

    def __init__(self, name: str, email: str, phone: str) -> None:
        """Initialise common person attributes with validation."""
        self.name: str = _require_text(name, "name")
        self._email: str = _validate_email(email, "email")
        self.__phone: str = _validate_phone(phone, "phone")

    @property
    def email(self) -> str:
        """Read-only access to protected email attribute."""
        return self._email

    @property
    def phone(self) -> str:
        """Return the person's 10-digit phone number."""
        return self.__phone

    @phone.setter
    def phone(self, value: str) -> None:
        """Set phone number, rejecting anything other than 10 numeric digits."""
        self.__phone = _validate_phone(value, "phone")

    @abstractmethod
    def get_role(self) -> str:
        """Return the academy role name for this person."""

    @classmethod
    @abstractmethod
    def from_row(cls, row: sqlite3.Row | dict) -> "Person":
        """Construct an instance from a sqlite3.Row or dictionary-like row."""


class Student(Person):
    """Represents a student enrolled or registered at PlayArena."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str,
        date_of_birth: date | str,
        city: str,
        emergency_contact_name: str | None = None,
        emergency_contact_phone: str | None = None,
        student_id: int | None = None,
    ) -> None:
        """Initialise a Student and enforce age and emergency-contact rules."""
        super().__init__(name=name, email=email, phone=phone)
        self.student_id = _require_optional_id(student_id, "student_id")
        self.date_of_birth = _parse_iso_date(date_of_birth, "date_of_birth")

        if self.date_of_birth > date.today():
            raise InvalidAgeError("date_of_birth cannot be in the future.")
        if self.age < MIN_AGE:
            raise InvalidAgeError(
                f"Student must be at least {MIN_AGE} years old (got {self.age})."
            )

        self.city = _require_text(city, "city")

        cleaned_ec_name = (
            _require_text(emergency_contact_name, "emergency_contact_name")
            if emergency_contact_name is not None and str(emergency_contact_name).strip()
            else None
        )
        cleaned_ec_phone = (
            _validate_phone(emergency_contact_phone, "emergency_contact_phone")
            if emergency_contact_phone is not None and str(emergency_contact_phone).strip()
            else None
        )

        if self.age < ADULT_AGE and (not cleaned_ec_name or not cleaned_ec_phone):
            raise ValueError(
                "Students under 18 must provide both emergency_contact_name and "
                "emergency_contact_phone."
            )

        self.emergency_contact_name = cleaned_ec_name
        self.emergency_contact_phone = cleaned_ec_phone

    @property
    def age(self) -> int:
        """Return the student's current age in completed years."""
        return _calculate_age(self.date_of_birth)

    def get_role(self) -> str:
        """Return role identifier for a student."""
        return "Student"

    def __str__(self) -> str:
        id_label = f"#{self.student_id}" if self.student_id is not None else "New"
        return (
            f"Student({id_label} | {self.name} | Age {self.age} | "
            f"{self.city} | Phone: {self.phone})"
        )

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict) -> "Student":
        """Build a Student object from a database row or dictionary."""
        data = _row_to_dict(row)
        name = data["student_name"] if "student_name" in data else data["name"]
        return cls(
            student_id=data.get("student_id"),
            name=name,
            email=data["email"],
            phone=data["phone"],
            date_of_birth=data["date_of_birth"],
            city=data["city"],
            emergency_contact_name=data.get("emergency_contact_name"),
            emergency_contact_phone=data.get("emergency_contact_phone"),
        )


class Coach(Person, Reportable):
    """Represents a sports coach who can also generate a summary report."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str,
        specialisation: str,
        hourly_rate: float,
        joining_date: date | str,
        coach_id: int | None = None,
    ) -> None:
        """Initialise a Coach and validate coaching rate and joining date."""
        super().__init__(name=name, email=email, phone=phone)
        self.coach_id = _require_optional_id(coach_id, "coach_id")
        self.specialisation = _require_text(specialisation, "specialisation")
        self.hourly_rate = _require_positive_float(hourly_rate, "hourly_rate")
        self.joining_date = _parse_iso_date(joining_date, "joining_date")

    def get_role(self) -> str:
        """Return role identifier for a coach."""
        return "Coach"

    def generate_report(self) -> str:
        """Generate a readable summary report for this coach."""
        return (
            f"Coach Report - {self.name} ({self.specialisation}) | "
            f"Rate: Rs. {self.hourly_rate:.2f}/hr | "
            f"Joined: {self.joining_date.isoformat()} | Contact: {self.phone}"
        )

    def __str__(self) -> str:
        id_label = f"#{self.coach_id}" if self.coach_id is not None else "New"
        return (
            f"Coach({id_label} | {self.name} | {self.specialisation} | "
            f"Rs. {self.hourly_rate:.2f}/hr)"
        )

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict) -> "Coach":
        """Build a Coach object from a database row or dictionary."""
        data = _row_to_dict(row)
        name = data["coach_name"] if "coach_name" in data else data["name"]
        return cls(
            coach_id=data.get("coach_id"),
            name=name,
            email=data["email"],
            phone=data["phone"],
            specialisation=data["specialisation"],
            hourly_rate=data["hourly_rate"],
            joining_date=data["joining_date"],
        )


class Batch(Reportable):
    """Represents a coaching batch with capacity, fee, schedule, and occupancy."""

    def __init__(
        self,
        batch_code: str,
        sport_id: int,
        coach_id: int,
        start_date: date | str,
        end_date: date | str,
        timing: str,
        capacity: int,
        fee: float,
        status: str = "Open",
        batch_id: int | None = None,
        enrolled_count: int = 0,
        sport_name: str | None = None,
        coach_name: str | None = None,
    ) -> None:
        """Initialise a Batch and validate dates, capacity, fee, and status."""
        self.batch_id = _require_optional_id(batch_id, "batch_id")
        self.batch_code = _require_text(batch_code, "batch_code")
        self.sport_id = _require_positive_int(sport_id, "sport_id")
        self.coach_id = _require_positive_int(coach_id, "coach_id")

        self.start_date = _parse_iso_date(start_date, "start_date")
        self.end_date = _parse_iso_date(end_date, "end_date")
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be strictly after start_date.")

        self.timing = _require_text(timing, "timing")

        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise ValueError("capacity must be an integer.")
        if not (MIN_CAPACITY <= capacity <= MAX_CAPACITY):
            raise ValueError(
                f"capacity must be between {MIN_CAPACITY} and {MAX_CAPACITY}."
            )
        self.capacity = capacity

        self.fee = _require_positive_float(fee, "fee")

        status_clean = _require_text(status, "status")
        if status_clean not in VALID_BATCH_STATUSES:
            raise ValueError(f"status must be one of {VALID_BATCH_STATUSES}.")
        self.status = status_clean

        if isinstance(enrolled_count, bool) or not isinstance(enrolled_count, int) or enrolled_count < 0:
            raise ValueError("enrolled_count must be a non-negative integer.")
        self.enrolled_count = enrolled_count
        self.sport_name = sport_name
        self.coach_name = coach_name

    def occupancy_percent(self) -> float:
        """Return current batch occupancy percentage rounded to 2 decimal places."""
        return round((self.enrolled_count / self.capacity) * 100, 2)

    def is_full(self) -> bool:
        """Return True when active enrollments reach capacity or status is Full."""
        return self.enrolled_count >= self.capacity or self.status == "Full"

    def occupancy_band(self) -> str:
        """Classify batch occupancy as Low (<40%), Medium (40-79%), or High (80%+)."""
        pct = self.occupancy_percent()
        if pct < 40:
            return "Low"
        if pct < 80:
            return "Medium"
        return "High"

    def generate_report(self) -> str:
        """Generate a formatted occupancy and fee report for this batch."""
        sport_label = self.sport_name or f"Sport #{self.sport_id}"
        return (
            f"Batch {self.batch_code} ({sport_label}) | Timing: {self.timing} | "
            f"Occupancy: {self.enrolled_count}/{self.capacity} "
            f"({self.occupancy_percent():.2f}% - {self.occupancy_band()}) | "
            f"Fee: Rs. {self.fee:.2f} | Status: {self.status}"
        )

    def __str__(self) -> str:
        return (
            f"Batch({self.batch_code} | {self.timing} | "
            f"{self.enrolled_count}/{self.capacity} | Rs. {self.fee:.2f} | {self.status})"
        )

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict) -> "Batch":
        """Build a Batch object from a database row or dictionary."""
        data = _row_to_dict(row)
        return cls(
            batch_id=data.get("batch_id"),
            batch_code=data["batch_code"],
            sport_id=data["sport_id"],
            coach_id=data["coach_id"],
            start_date=data["start_date"],
            end_date=data["end_date"],
            timing=data["timing"],
            capacity=data["capacity"],
            fee=data["fee"],
            status=data.get("status") or "Open",
            enrolled_count=0 if data.get("enrolled_count") is None else data.get("enrolled_count"),
            sport_name=data.get("sport_name"),
            coach_name=data.get("coach_name"),
        )


class Enrollment:
    """Links a Student to a Batch with an enrollment date and status."""

    def __init__(
        self,
        student_id: int,
        batch_id: int,
        enrollment_date: date | str | None = None,
        status: str = "Active",
        enrollment_id: int | None = None,
    ) -> None:
        """Initialise an Enrollment and validate IDs, date, and status."""
        self.enrollment_id = _require_optional_id(enrollment_id, "enrollment_id")
        self.student_id = _require_positive_int(student_id, "student_id")
        self.batch_id = _require_positive_int(batch_id, "batch_id")
        self.enrollment_date = (
            _parse_iso_date(enrollment_date, "enrollment_date")
            if enrollment_date is not None
            else date.today()
        )
        status_clean = _require_text(status, "status")
        if status_clean not in VALID_ENROLLMENT_STATUSES:
            raise ValueError(f"status must be one of {VALID_ENROLLMENT_STATUSES}.")
        self.status = status_clean

    def __str__(self) -> str:
        id_label = f"#{self.enrollment_id}" if self.enrollment_id is not None else "New"
        return (
            f"Enrollment({id_label} | Student #{self.student_id} -> "
            f"Batch #{self.batch_id} | {self.enrollment_date.isoformat()} | {self.status})"
        )

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict) -> "Enrollment":
        """Build an Enrollment object from a database row or dictionary."""
        data = _row_to_dict(row)
        return cls(
            enrollment_id=data.get("enrollment_id"),
            student_id=data["student_id"],
            batch_id=data["batch_id"],
            enrollment_date=data.get("enrollment_date"),
            status=data.get("status") or "Active",
        )


class Payment:
    """Represents a fee payment recorded against an Enrollment."""

    def __init__(
        self,
        enrollment_id: int,
        amount: float,
        mode: str,
        payment_date: date | str | None = None,
        payment_id: int | None = None,
    ) -> None:
        """Initialise a Payment and validate amount, date, and payment mode."""
        self.payment_id = _require_optional_id(payment_id, "payment_id")
        self.enrollment_id = _require_positive_int(enrollment_id, "enrollment_id")
        self.amount = _require_positive_float(amount, "amount")
        self.payment_date = (
            _parse_iso_date(payment_date, "payment_date")
            if payment_date is not None
            else date.today()
        )
        mode_clean = _require_text(mode, "mode")
        if mode_clean not in VALID_PAYMENT_MODES:
            raise ValueError(f"mode must be one of {VALID_PAYMENT_MODES}.")
        self.mode = mode_clean

    @staticmethod
    def calculate_amount(
        fee: float,
        discount: float = 0,
        *,
        scholarship: float | None = None,
    ) -> float:
        """Calculate payable fee with optional percentage discount and scholarship waiver.

        Python does not support classic compile-time method overloading (as in Java
        or C++): defining multiple methods with the same name in a class causes the
        later definition to overwrite the earlier one in the class namespace
        dictionary. Instead, Python achieves flexible call signatures using default
        parameter values and keyword-only arguments within a single method.

        Supported call patterns:
        - calculate_amount(fee): full fee with no reductions.
        - calculate_amount(fee, discount): applies a percentage discount (0-100%).
        - calculate_amount(fee, discount=..., scholarship=...): applies percentage
          discount first, then subtracts a flat scholarship amount (floored at 0.0).
        """
        base_fee = _require_positive_float(fee, "fee")

        if isinstance(discount, bool) or not isinstance(discount, (int, float)):
            raise ValueError("discount must be a number between 0 and 100.")
        if not (0 <= discount <= 100):
            raise ValueError("discount percentage must be between 0 and 100.")

        net_amount = base_fee * (1.0 - (float(discount) / 100.0))

        if scholarship is not None:
            if isinstance(scholarship, bool) or not isinstance(scholarship, (int, float)):
                raise ValueError("scholarship must be a non-negative number.")
            if scholarship < 0:
                raise ValueError("scholarship cannot be negative.")
            net_amount = max(0.0, net_amount - float(scholarship))

        return round(net_amount, 2)

    def __str__(self) -> str:
        id_label = f"#{self.payment_id}" if self.payment_id is not None else "New"
        return (
            f"Payment({id_label} | Enrollment #{self.enrollment_id} | "
            f"Rs. {self.amount:.2f} | {self.mode} | {self.payment_date.isoformat()})"
        )

    @classmethod
    def from_row(cls, row: sqlite3.Row | dict) -> "Payment":
        """Build a Payment object from a database row or dictionary."""
        data = _row_to_dict(row)
        return cls(
            payment_id=data.get("payment_id"),
            enrollment_id=data["enrollment_id"],
            amount=data["amount"],
            payment_date=data.get("payment_date"),
            mode=data["mode"],
        )


def demonstrate_polymorphism(people: list[Person]) -> list[str]:
    """Iterate over a mixed list of Student and Coach objects polymorphically.

    Calls get_role() on every Person and safely checks isinstance(..., Reportable)
    before calling generate_report().
    """
    summaries: list[str] = []
    for person in people:
        role = person.get_role()
        if isinstance(person, Reportable):
            summaries.append(f"[{role}] {person.generate_report()}")
        else:
            summaries.append(f"[{role}] {person}")
    return summaries


if __name__ == "__main__":
    sample_people: list[Person] = [
        Student(
            student_id=1,
            name="Arjun Kulkarni",
            email="arjun.kulkarni@student.example",
            phone="9840011111",
            date_of_birth="2012-05-14",
            city="Chennai",
            emergency_contact_name="Suresh Kulkarni",
            emergency_contact_phone="9840090001",
        ),
        Coach(
            coach_id=1,
            name="Raghav Mohan",
            email="raghav.mohan@playarena.example",
            phone="9000012345",
            specialisation="Cricket",
            hourly_rate=1200.00,
            joining_date="2023-04-10",
        ),
    ]
    for line in demonstrate_polymorphism(sample_people):
        print(line)
