import json
import uuid
from models import CandidateRecord, Evidence, SkillEntry, ExperienceEntry, EducationEntry

def extract(path: str) -> CandidateRecord:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        cid = data.get("id") or str(uuid.uuid4())
        
        fn_val = data.get("full_name")
        fn = Evidence(fn_val, "linkedin", 2, 1.0, []) if fn_val else None
        
        hl_val = data.get("headline")
        hl = Evidence(hl_val, "linkedin", 2, 1.0, []) if hl_val else None
        
        loc_val = data.get("location")
        loc = Evidence(loc_val, "linkedin", 2, 1.0, []) if loc_val else None
        
        em_val = data.get("email")
        ems = [Evidence(em_val, "linkedin", 2, 1.0, [])] if em_val else []
        
        ph_val = data.get("phone")
        phs = [Evidence(ph_val, "linkedin", 2, 1.0, [])] if ph_val else []
        
        lnks = {}
        if data.get("linkedin_url"): lnks["linkedin"] = data.get("linkedin_url")
        if data.get("github_url"): lnks["github"] = data.get("github_url")
        if data.get("portfolio_url"): lnks["portfolio"] = data.get("portfolio_url")
            
        sks = [SkillEntry(s, 1.0, ["linkedin"]) for s in data.get("skills", [])]
            
        exps = [ExperienceEntry(e.get("company", ""), e.get("title", ""), e.get("start", ""), e.get("end"), e.get("description")) for e in data.get("experience", [])]
            
        edus = [EducationEntry(e.get("institution", ""), e.get("degree"), e.get("field"), e.get("end_year")) for e in data.get("education", [])]
            
        return CandidateRecord(cid, fn, ems, phs, loc, lnks, hl, sks, exps, edus, [])
    except Exception:
        return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
