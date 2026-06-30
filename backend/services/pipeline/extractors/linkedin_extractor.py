import uuid
from ..models import CandidateRecord, Evidence, SkillEntry, ExperienceEntry, EducationEntry, ProvenanceEntry

def extract(data: dict) -> CandidateRecord:
    try:
        candidate_id = data.get("id") or str(uuid.uuid4())
        
        full_name_val = data.get("full_name")
        full_name = Evidence(full_name_val, "linkedin", 2, 1.0, []) if full_name_val else None
        
        headline_val = data.get("headline")
        headline = Evidence(headline_val, "linkedin", 2, 1.0, []) if headline_val else None
        
        loc_data = data.get("location")
        location = Evidence(loc_data, "linkedin", 2, 1.0, []) if loc_data else None
        
        emails = []
        if email_val := data.get("email"):
            emails.append(Evidence(email_val, "linkedin", 2, 1.0, []))
            
        phones = []
        if phone_val := data.get("phone"):
            phones.append(Evidence(phone_val, "linkedin", 2, 1.0, []))
            
        links = {}
        for link_type in ["linkedin_url", "github_url", "portfolio_url"]:
            if link_val := data.get(link_type):
                links[link_type.replace('_url', '')] = link_val
                
        skills = []
        for skill_name in data.get("skills", []):
            skills.append(SkillEntry(skill_name, 1.0, ["linkedin"]))
            
        experiences = []
        for exp in data.get("experience", []):
            experiences.append(ExperienceEntry(
                company=exp.get("company", ""),
                title=exp.get("title", ""),
                start=exp.get("start", ""),
                end=exp.get("end"),
                summary=exp.get("description")
            ))
            
        educations = []
        for edu in data.get("education", []):
            educations.append(EducationEntry(
                institution=edu.get("institution", ""),
                degree=edu.get("degree"),
                field=edu.get("field"),
                end_year=edu.get("end_year")
            ))
            
        provenances = []
        if full_name: provenances.append(ProvenanceEntry("full_name", "linkedin", "extracted"))
        if headline: provenances.append(ProvenanceEntry("headline", "linkedin", "extracted"))
        if location: provenances.append(ProvenanceEntry("location", "linkedin", "extracted"))
        if emails: provenances.append(ProvenanceEntry("emails", "linkedin", "extracted"))
        if phones: provenances.append(ProvenanceEntry("phones", "linkedin", "extracted"))
        if links: provenances.append(ProvenanceEntry("links", "linkedin", "extracted"))
        if skills: provenances.append(ProvenanceEntry("skills", "linkedin", "extracted"))
        if experiences: provenances.append(ProvenanceEntry("experience", "linkedin", "extracted"))
        if educations: provenances.append(ProvenanceEntry("education", "linkedin", "extracted"))
            
        return CandidateRecord(candidate_id, full_name, emails, phones, location, links, headline, skills, experiences, educations, provenances)
    except Exception:
        return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
