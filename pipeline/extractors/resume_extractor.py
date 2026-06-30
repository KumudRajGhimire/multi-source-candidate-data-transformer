import re
import uuid
from models import CandidateRecord, Evidence, SkillEntry, ExperienceEntry, EducationEntry

def extract(path: str) -> CandidateRecord:
    try:
        with open(path, "r", encoding="utf-8") as f:
            txt = f.read()
        lines = txt.splitlines()
        
        fn_val = next((ln.strip() for ln in lines if ln.strip()), None)
        fn = Evidence(fn_val, "resume", 3, 0.8, []) if fn_val else None
        
        ems, phs, sks, exps, edus = [], [], [], [], []
        try:
            m = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', txt)
            if m: ems = [Evidence(m.group(0), "resume", 3, 0.9, [])]
        except Exception: err = 1
        
        try:
            m = re.search(r'(?:\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}', txt)
            if m: phs = [Evidence(m.group(0), "resume", 3, 0.7, [])]
        except Exception: err = 1
        
        try:
            idx = next((i for i, ln in enumerate(lines) if re.match(r'^\s*skills?\s*$', ln, re.IGNORECASE)), -1)
            if idx != -1:
                st = ""
                for ln in lines[idx+1:]:
                    if re.match(r'^\s*(experience|work history|education)\s*$', ln, re.IGNORECASE): break
                    st += ln + " "
                sks = [SkillEntry(p.strip(), 0.6, ["resume"]) for p in st.split(',') if p.strip()]
        except Exception: err = 1
            
        try:
            idx = next((i for i, ln in enumerate(lines) if re.match(r'^\s*(experience|work history)\s*$', ln, re.IGNORECASE)), -1)
            if idx != -1:
                el = []
                for ln in lines[idx+1:]:
                    if re.match(r'^\s*(skills?|education)\s*$', ln, re.IGNORECASE): break
                    el.append(ln)
                if et := "\n".join(el).strip():
                    exps = [ExperienceEntry("Parsed Experience", "", "", None, et)]
        except Exception: err = 1
            
        try:
            idx = next((i for i, ln in enumerate(lines) if re.match(r'^\s*education\s*$', ln, re.IGNORECASE)), -1)
            if idx != -1:
                el = []
                for ln in lines[idx+1:]:
                    if re.match(r'^\s*(skills?|experience|work history)\s*$', ln, re.IGNORECASE): break
                    el.append(ln)
                if et := "\n".join(el).strip():
                    edus = [EducationEntry("Parsed Education", None, None, None)]
        except Exception: err = 1
            
        return CandidateRecord(str(uuid.uuid4()), fn, ems, phs, None, {}, None, sks, exps, edus, [])
    except Exception:
        return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
