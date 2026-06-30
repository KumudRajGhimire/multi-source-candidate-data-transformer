import uuid
import hashlib
from ..models import CandidateRecord, Evidence, ExperienceEntry, ProvenanceEntry

def extract(row: dict) -> CandidateRecord:
    try:
        email_val = row.get("email", "").strip()
        candidate_id = hashlib.sha256(email_val.lower().encode()).hexdigest() if email_val else str(uuid.uuid4())
        
        full_name_val = row.get("name", "").strip()
        full_name = Evidence(full_name_val, "csv", 1, 1.0, []) if full_name_val else None
        
        emails = []
        if email_val:
            emails.append(Evidence(email_val, "csv", 1, 1.0, []))
            
        phones = []
        if phone_val := str(row.get("phone", "")).strip():
            phones.append(Evidence(phone_val, "csv", 1, 1.0, []))
            
        experiences = []
        company = row.get("current_company", "").strip()
        title = row.get("title", "").strip()
        if company or title:
            experiences.append(ExperienceEntry(company, title, "", None, None))
            
        provenances = []
        if full_name_val: provenances.append(ProvenanceEntry("full_name", "csv", "extracted"))
        if email_val: provenances.append(ProvenanceEntry("emails", "csv", "extracted"))
        if phones: provenances.append(ProvenanceEntry("phones", "csv", "extracted"))
        if experiences: provenances.append(ProvenanceEntry("experience", "csv", "extracted"))
        
        return CandidateRecord(candidate_id, full_name, emails, phones, None, {}, None, [], experiences, [], provenances)
    except Exception:
        return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
