import argparse
import json
import sys
import os

from fingerprint import fingerprint
from extractors import csv_extractor, linkedin_extractor, resume_extractor
from normalizers import phone, date, email, skills
from merger import merge
from deriver import derive
from projector import project
from validator import validate

def run(csv_path: str, linkedin_path: str, resume_path: str, config_path: str) -> dict:
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
            
        with open(os.path.join(os.path.dirname(__file__), "skill_aliases.json"), "r", encoding="utf-8") as f:
            al_map = json.load(f)
            
        srcs = [
            {"type": "csv", "path": csv_path, "mod": csv_extractor},
            {"type": "linkedin", "path": linkedin_path, "mod": linkedin_extractor},
            {"type": "resume", "path": resume_path, "mod": resume_extractor}
        ]
        
        recs = []
        warns = []
        
        for s in srcs:
            tr = fingerprint(s)
            if tr == 0: continue
            
            try:
                r = s["mod"].extract(s["path"])
                
                for ev in r.emails:
                    n = email.normalize(ev.value)
                    if n: ev.value = n
                for ev in r.phones:
                    n = phone.normalize(ev.value)
                    if n: ev.value = n
                for sk in r.skills:
                    c, cf = skills.canonicalize(sk.name, al_map)
                    sk.name = c
                    sk.confidence = cf
                for ex in r.experience:
                    n = date.normalize(ex.start)
                    if n: ex.start = n
                    if ex.end:
                        n2 = date.normalize(ex.end)
                        if n2: ex.end = n2
                        
                recs.append(r)
            except Exception as e:
                warns.append({"source": s["type"], "issue": str(e)})
                
        m_rec = merge(recs)
        drv = derive(m_rec)
        out = project(m_rec, drv, cfg)
        is_v, vw = validate(out, cfg)
        warns.extend(vw)
        
        return {"profile": out, "valid": is_v, "warnings": warns}
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--linkedin", required=True)
    parser.add_argument("--resume", required=True)
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    
    res = run(args.csv, args.linkedin, args.resume, args.config)
    print(json.dumps(res, indent=2))
