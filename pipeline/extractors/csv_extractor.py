import csv
import hashlib
import uuid
from models import CandidateRecord, Evidence, ExperienceEntry

def extract(path: str) -> CandidateRecord:
    try:
        with open(path, "r", encoding="utf-8") as f:
            rdr = csv.DictReader(f)
            try:
                row = next(rdr)
            except StopIteration:
                return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
                
        em = row.get("email", "").strip()
        cid = hashlib.sha256(em.lower().encode()).hexdigest() if em else str(uuid.uuid4())
        
        fn_val = row.get("name", "").strip()
        fn = Evidence(fn_val, "csv", 1, 1.0, []) if fn_val else None
        
        ems = [Evidence(em, "csv", 1, 1.0, [])] if em else []
        
        ph_val = row.get("phone", "").strip()
        phs = [Evidence(ph_val, "csv", 1, 1.0, [])] if ph_val else []
        
        c_comp = row.get("current_company", "").strip()
        c_tit = row.get("title", "").strip()
        exps = []
        if c_comp or c_tit:
            exps = [ExperienceEntry(c_comp, c_tit, "", None, None)]
            
        return CandidateRecord(cid, fn, ems, phs, None, {}, None, [], exps, [], [])
    except Exception:
        return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
