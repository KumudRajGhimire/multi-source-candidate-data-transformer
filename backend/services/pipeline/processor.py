import json
import os

from .extractors import csv_extractor, linkedin_extractor, resume_extractor
from .normalizers import phone, date, email, skills
from .merger import merge
from .deriver import derive
from .projector import project
from .validator import validate

def process_candidate(recruiter_data: dict, resume_text: str = None, linkedin_data: dict = None) -> dict:
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
        
    aliases_path = os.path.join(os.path.dirname(__file__), "skill_aliases.json")
    with open(aliases_path, "r", encoding="utf-8") as f:
        alias_map = json.load(f)
        
    records = []
    warnings = []
    
    # Process Recruiter Data (CSV)
    if recruiter_data:
        try:
            record = csv_extractor.extract(recruiter_data)
            records.append(record)
        except Exception as e:
            warnings.append({"source": "csv", "issue": str(e)})

    # Process Resume
    if resume_text:
        try:
            record = resume_extractor.extract(resume_text)
            records.append(record)
        except Exception as e:
            warnings.append({"source": "resume", "issue": str(e)})

    # Process LinkedIn
    if linkedin_data:
        try:
            record = linkedin_extractor.extract(linkedin_data)
            records.append(record)
        except Exception as e:
            warnings.append({"source": "linkedin", "issue": str(e)})

    # Normalize extracted data
    for record in records:
        for ev in record.emails:
            normalized = email.normalize(ev.value)
            if normalized: ev.value = normalized
        for ev in record.phones:
            normalized = phone.normalize(ev.value)
            if normalized: ev.value = normalized
        for skill in record.skills:
            canonical, confidence = skills.canonicalize(skill.name, alias_map)
            skill.name = canonical
            skill.confidence = confidence
        for exp in record.experience:
            normalized = date.normalize(exp.start)
            if normalized: exp.start = normalized
            if exp.end:
                normalized_end = date.normalize(exp.end)
                if normalized_end: exp.end = normalized_end
                    
    if not records:
        return {"profile": {}, "valid": False, "warnings": [{"issue": "No data sources successfully parsed"}]}
        
    merged_record = merge(records)
    derived_fields = derive(merged_record)
    projected_profile = project(merged_record, derived_fields, config)
    
    # Add derived fields explicitly so validator can check them if needed
    projected_profile["years_experience"] = derived_fields.get("years_experience")
    projected_profile["overall_confidence"] = derived_fields.get("overall_confidence")
    
    is_valid, validation_warnings = validate(projected_profile, config)
    warnings.extend(validation_warnings)
    
    return {
        "profile": projected_profile,
        "valid": is_valid,
        "warnings": warnings,
        "provenances": [
            {"field": p.field, "source": p.source, "method": p.method} 
            for p in merged_record.provenance
        ]
    }
