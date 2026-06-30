from datetime import datetime
from .models import CandidateRecord

def _calculate_month_difference(start_date: str, end_date: str) -> int:
    try:
        start_year, start_month = map(int, start_date.split('-'))
        end_year, end_month = map(int, end_date.split('-'))
        return (end_year - start_year) * 12 + (end_month - start_month)
    except Exception:
        return 0

def derive(record: CandidateRecord) -> dict:
    years_of_experience = None
    if record.experience:
        date_ranges = []
        for exp in record.experience:
            if exp.start:
                effective_end = exp.end or datetime.now().strftime("%Y-%m")
                date_ranges.append([exp.start, effective_end])
                
        if date_ranges:
            date_ranges.sort(key=lambda x: x[0])
            merged_ranges = [date_ranges[0]]
            for current_range in date_ranges[1:]:
                previous_range = merged_ranges[-1]
                if current_range[0] <= previous_range[1]:
                    previous_range[1] = max(previous_range[1], current_range[1])
                else:
                    merged_ranges.append(current_range)
                    
            total_months = sum(_calculate_month_difference(r[0], r[1]) for r in merged_ranges)
            years_of_experience = round(total_months / 12.0, 1)

    confidence_values = []
    weights = []
    
    def _add_confidence(evidences, weight, base_score=0):
        if not evidences: return
        tier_weights = {1: 1.0, 2: 0.9, 3: 0.75}
        total_confidence = 0.0
        for evidence in evidences:
            evidence_confidence = evidence.parse_quality * tier_weights.get(evidence.tier, 0.75)
            if hasattr(evidence, 'corroborated_by'):
                evidence_confidence += 0.05 * len(evidence.corroborated_by)
            total_confidence += min(1.0, evidence_confidence)
            
        confidence_values.append(base_score + (total_confidence / len(evidences)) * weight)
        weights.append(weight)
        
    _add_confidence([record.full_name] if record.full_name else [], 2)
    _add_confidence(record.emails, 2)
    _add_confidence(record.phones, 1)
    _add_confidence([record.headline] if record.headline else [], 1)
    
    if record.skills:
        avg_skills_confidence = sum(s.confidence for s in record.skills) / len(record.skills)
        confidence_values.append(avg_skills_confidence * 1)
        weights.append(1)
        
    if record.experience:
        confidence_values.append(1.0 * 2)
        weights.append(2)
        
    if record.education:
        confidence_values.append(1.0 * 1)
        weights.append(1)
        
    overall_confidence = sum(confidence_values) / sum(weights) if weights else 0.0
    return {"years_experience": years_of_experience, "overall_confidence": round(overall_confidence, 3)}
