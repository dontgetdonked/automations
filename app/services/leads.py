from dataclasses import dataclass, fields
from typing import Optional

# Order matters: this is the sequence in which missing fields get asked.
REQUIRED_FIELDS = ("service", "location", "property_type", "area_m2", "name", "phone")

QUESTIONS: dict[str, str] = {
    "service": "Ce tip de lucrare vă interesează (renovare completă, baie, bucătărie etc.)?",
    "location": "În ce localitate/sector se află imobilul?",
    "property_type": "Este apartament, casă sau spațiu de birou?",
    "area_m2": "Aproximativ câți metri pătrați are proprietatea?",
    "name": "Cum vă putem adresa? Care este numele dvs.?",
    "phone": "Ne lăsați un număr de telefon la care vă putem contacta?",
}

COMPLETION_MESSAGE = (
    "Mulțumim! Am notat toate detaliile, un specialist Renova Modern vă va contacta în curând."
)


@dataclass
class LeadData:
    intent: Optional[str] = None
    name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    property_type: Optional[str] = None
    area_m2: Optional[int] = None
    service: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "LeadData":
        known_fields = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known_fields})

    def merge(self, extracted: dict) -> "LeadData":
        """New non-null values from the AI overwrite old ones; unmentioned fields
        (None) never erase what we already know."""
        updated = {**self.__dict__, **{k: v for k, v in extracted.items() if v is not None}}
        return LeadData(**updated)

    def is_complete(self) -> bool:
        return all(getattr(self, field) is not None for field in REQUIRED_FIELDS)

    def first_missing_field(self) -> Optional[str]:
        for field in REQUIRED_FIELDS:
            if getattr(self, field) is None:
                return field
        return None


def decide_next_action(lead: LeadData) -> tuple[str, Optional[str]]:
    """Python owns this decision, not the AI. Returns ("ask", field) or ("complete", None)."""
    missing = lead.first_missing_field()
    if missing is None:
        return "complete", None
    return "ask", missing


def next_question(field: str) -> str:
    return QUESTIONS[field]
