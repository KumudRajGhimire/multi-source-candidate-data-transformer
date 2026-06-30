from dataclasses import dataclass
from typing import Any

@dataclass
class Evidence:
    value: Any
    source: str
    tier: int
    parse_quality: float
    corroborated_by: list[str]

@dataclass
class SkillEntry:
    name: str
    confidence: float
    sources: list[str]

@dataclass
class ExperienceEntry:
    company: str
    title: str
    start: str
    end: str | None
    summary: str | None

@dataclass
class EducationEntry:
    institution: str
    degree: str | None
    field: str | None
    end_year: int | None

@dataclass
class ProvenanceEntry:
    field: str
    source: str
    method: str

@dataclass
class CandidateRecord:
    candidate_id: str
    full_name: Evidence | None
    emails: list[Evidence]
    phones: list[Evidence]
    location: Evidence | None
    links: dict[str, str]
    headline: Evidence | None
    skills: list[SkillEntry]
    experience: list[ExperienceEntry]
    education: list[EducationEntry]
    provenance: list[ProvenanceEntry]
