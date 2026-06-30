import re
from rapidfuzz import fuzz
from .models import CandidateRecord, Evidence, SkillEntry, ExperienceEntry, EducationEntry, ProvenanceEntry

def _calculate_overlap(string1: str, string2: str) -> float:
    if not string1 or not string2: return 0.0
    return fuzz.token_sort_ratio(string1, string2) / 100.0

def _check_dates_disjoint(start1: str, end1: str | None, start2: str, end2: str | None) -> bool:
    if not start1 or not start2: return False
    effective_end1 = end1 or "9999-99"
    effective_end2 = end2 or "9999-99"
    return effective_end1 < start2 or effective_end2 < start1

def _vote_evidence(evidences: list[Evidence], field_name: str, provenances: list[ProvenanceEntry]) -> Evidence | None:
    if not evidences: return None
    unique_values = set(str(e.value) for e in evidences)
    if len(unique_values) == 1:
        best_evidence = evidences[0]
        best_evidence.corroborated_by = list(set([e.source for e in evidences] + best_evidence.corroborated_by))
        best_evidence.parse_quality = min(1.0, best_evidence.parse_quality + 0.15)
        return best_evidence
    
    evidences.sort(key=lambda x: (x.tier, x.parse_quality), reverse=True)
    provenances.append(ProvenanceEntry(field_name, evidences[0].source, "conflict_resolved"))
    return evidences[0]

def merge(records: list[CandidateRecord]) -> CandidateRecord:
    candidate_id = next((record.candidate_id for record in records if record.candidate_id), "")
    
    provenances = []
    for record in records:
        provenances.extend(record.provenance)
        
    merged_full_name = _vote_evidence([record.full_name for record in records if record.full_name], "full_name", provenances)
    merged_headline = _vote_evidence([record.headline for record in records if record.headline], "headline", provenances)
    merged_location = _vote_evidence([record.location for record in records if record.location], "location", provenances)
    
    emails_dict = {}
    for record in records:
        for email_ev in record.emails:
            key = str(email_ev.value).lower()
            if key not in emails_dict or email_ev.parse_quality > emails_dict[key].parse_quality:
                emails_dict[key] = email_ev
    merged_emails = list(emails_dict.values())
    
    phones_dict = {}
    for record in records:
        for phone_ev in record.phones:
            if phone_ev.value not in phones_dict or phone_ev.parse_quality > phones_dict[phone_ev.value].parse_quality:
                phones_dict[phone_ev.value] = phone_ev
    merged_phones = list(phones_dict.values())
    
    merged_links = {}
    for record in records:
        merged_links.update(record.links)
        
    skills_dict = {}
    for record in records:
        for skill in record.skills:
            if skill.name not in skills_dict:
                skills_dict[skill.name] = []
            skills_dict[skill.name].append(skill)
            
    merged_skills = []
    for skill_name, skill_list in skills_dict.items():
        avg_confidence = sum(s.confidence for s in skill_list) / len(skill_list)
        final_confidence = min(1.0, avg_confidence + 0.05 * (len(skill_list) - 1))
        sources = list(set(src for s in skill_list for src in s.sources))
        merged_skills.append(SkillEntry(skill_name, final_confidence, sources))
        
    # Experiences: Prioritize structured LinkedIn (has start/end dates and clean company)
    # Since we can't tell the source directly here easily without changing models, 
    # we'll sort them by structural completeness.
    all_experiences = []
    for record in records:
        all_experiences.extend(record.experience)
        
    all_experiences.sort(key=lambda x: (1 if x.start else 0, 1 if x.title else 0), reverse=True)
            
    merged_experiences = []
    for current_exp in all_experiences:
        is_matched = False
        for merged_exp in merged_experiences:
            # Overlap in company and date
            company_match = _calculate_overlap(current_exp.company, merged_exp.company) > 0.75
            
            title_match = True
            if current_exp.title and merged_exp.title:
                title_match = _calculate_overlap(current_exp.title, merged_exp.title) > 0.5
                
            # Additional heuristic: if company name is very generic or parsed badly, merge if dates match perfectly
            is_disjoint = _check_dates_disjoint(current_exp.start, current_exp.end, merged_exp.start, merged_exp.end)
            
            if company_match and title_match and not is_disjoint:
                is_matched = True
                merged_exp.start = min(merged_exp.start, current_exp.start) if merged_exp.start and current_exp.start else (merged_exp.start or current_exp.start)
                
                valid_ends = [e for e in (merged_exp.end, current_exp.end) if e]
                merged_exp.end = max(valid_ends) if valid_ends and (None not in (merged_exp.end, current_exp.end)) else None
                
                if current_exp.summary and merged_exp.summary:
                    if _calculate_overlap(current_exp.summary, merged_exp.summary) < 0.8 and current_exp.summary not in merged_exp.summary and merged_exp.summary not in current_exp.summary:
                        # Append the distinct summary
                        merged_exp.summary = f"{merged_exp.summary}\n\n[Additional Context]:\n{current_exp.summary}"
                    elif len(current_exp.summary) > len(merged_exp.summary):
                        merged_exp.summary = current_exp.summary
                elif current_exp.summary:
                    merged_exp.summary = current_exp.summary
                    
                if merged_exp.title != current_exp.title and current_exp.title:
                    if merged_exp.title:
                        # Only append if they are different enough
                        if _calculate_overlap(merged_exp.title, current_exp.title) < 0.8:
                            merged_exp.title = f"{merged_exp.title} / {current_exp.title}"
                    else:
                        merged_exp.title = current_exp.title
                        
                provenances.append(ProvenanceEntry("experience", "multiple", "merged"))
                break
                
        if not is_matched:
            merged_experiences.append(current_exp)
            
    # Educations
    all_educations = []
    for record in records:
        all_educations.extend(record.education)
        
    all_educations.sort(key=lambda x: (1 if x.end_year else 0, 1 if x.degree else 0), reverse=True)
    
    merged_educations = []
    for edu in all_educations:
        is_matched = False
        for medu in merged_educations:
            if _calculate_overlap(edu.institution, medu.institution) > 0.75:
                is_matched = True
                medu.degree = medu.degree or edu.degree
                medu.field = medu.field or edu.field
                medu.end_year = medu.end_year or edu.end_year
                provenances.append(ProvenanceEntry("education", "multiple", "merged"))
                break
                
        if not is_matched:
            merged_educations.append(edu)
    
    return CandidateRecord(
        candidate_id=candidate_id,
        full_name=merged_full_name,
        emails=merged_emails,
        phones=merged_phones,
        location=merged_location,
        links=merged_links,
        headline=merged_headline,
        skills=merged_skills,
        experience=merged_experiences,
        education=merged_educations,
        provenance=provenances
    )
