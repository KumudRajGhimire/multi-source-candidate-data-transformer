import re
import uuid
import spacy
import dateparser
from ..models import CandidateRecord, Evidence, SkillEntry, ExperienceEntry, EducationEntry, ProvenanceEntry

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_lg")
except OSError:
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        nlp = None

def clean_line(line: str) -> str:
    # Remove dashed lines, markdown separators, decorative chars
    line = re.sub(r'[-=_*#]{3,}', '', line)
    return line.strip()

def extract(text_content: str) -> CandidateRecord:
    try:
        lines = [clean_line(l) for l in text_content.splitlines()]
        lines = [l for l in lines if l]
        
        sections = {
            "summary": [],
            "skills": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "header": []
        }
        
        current_section = "header"
        heading_map = {
            r'^\s*(skills|technical skills|core competencies)\s*$': "skills",
            r'^\s*(experience|work experience|work history|professional experience|employment)\s*$': "experience",
            r'^\s*(education|academic background|academics)\s*$': "education",
            r'^\s*(projects|personal projects)\s*$': "projects",
            r'^\s*(certifications|licenses)\s*$': "certifications",
            r'^\s*(summary|profile|about me)\s*$': "summary"
        }
        
        for line in lines:
            matched_heading = False
            for pattern, sec_name in heading_map.items():
                if re.match(pattern, line, re.IGNORECASE):
                    current_section = sec_name
                    matched_heading = True
                    break
            
            if not matched_heading:
                sections[current_section].append(line)
        
        full_name_val = sections["header"][0] if sections["header"] else None
        if full_name_val and nlp:
            doc = nlp(full_name_val)
            persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
            if persons:
                full_name_val = persons[0]
                
        full_name = Evidence(full_name_val, "resume", 3, 0.8, []) if full_name_val else None
        
        emails, phones = [], []
        for line in sections["header"] + sections["summary"]:
            if not emails:
                email_match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', line)
                if email_match:
                    emails.append(Evidence(email_match.group(0), "resume", 3, 0.9, []))
            if not phones:
                phone_match = re.search(r'(?:\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}', line)
                if phone_match:
                    phones.append(Evidence(phone_match.group(0), "resume", 3, 0.7, []))
                    
        skills = []
        for line in sections["skills"]:
            # Ignore headers/separators that leaked
            if re.match(r'^.*:.*$', line):
                line = line.split(":")[-1]
            parts = re.split(r'[,|;•]', line)
            for p in parts:
                p = p.strip()
                if p and len(p) > 1:
                    skills.append(SkillEntry(p, 0.6, ["resume"]))
                    
        experiences = []
        current_exp = None
        current_summary = []
        header_buffer = []
        
        def process_job():
            if current_exp:
                current_exp.summary = "\n".join(current_summary).strip()
                experiences.append(current_exp)
                
        for line in sections["experience"]:
            is_bullet = bool(re.match(r'^[\u2022\u25E6\u2023\u25B8\-\*]', line.strip()))
            
            is_date_line = False
            if not is_bullet:
                parts = re.split(r'[-–—to]', line, flags=re.IGNORECASE)
                parsed_dates = 0
                for p in parts:
                    if len(p.strip()) > 3 and any(char.isdigit() for char in p):
                        try:
                            if dateparser.parse(p.strip(), settings={'STRICT_PARSING': True}):
                                parsed_dates += 1
                        except:
                            pass
                if parsed_dates >= 1 or re.search(r'\b(20\d{2}|19\d{2}|Present|Current)\b', line, re.IGNORECASE):
                    is_date_line = True
                    
            if is_date_line:
                process_job()
                company = header_buffer[0] if len(header_buffer) > 0 else "Parsed Experience"
                title = header_buffer[1] if len(header_buffer) > 1 else ""
                
                # Split date into start and end
                date_parts = re.split(r'[-–—]|\bto\b', line, flags=re.IGNORECASE)
                start_raw = date_parts[0].strip() if len(date_parts) > 0 else line
                end_raw = date_parts[1].strip() if len(date_parts) > 1 else None
                
                current_exp = ExperienceEntry(company=company, title=title, start=start_raw, end=end_raw, summary="")
                
                header_buffer = []
                current_summary = []
            elif is_bullet:
                current_summary.append(line)
            else:
                if current_exp and len(current_summary) > 0:
                    header_buffer.append(line)
                elif current_exp:
                    current_summary.append(line)
                else:
                    header_buffer.append(line)
                    
        process_job()
            
        educations = []
        if sections["education"]:
            edu_text = "\n".join(sections["education"])
            if nlp:
                doc = nlp(edu_text)
                orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
                educations.append(EducationEntry(orgs[0] if orgs else "Parsed Education", None, None, None))
            else:
                educations.append(EducationEntry("Parsed Education", None, None, None))
                
        provenances = []
        if full_name: provenances.append(ProvenanceEntry("full_name", "resume", "extracted"))
        if emails: provenances.append(ProvenanceEntry("emails", "resume", "extracted"))
        if phones: provenances.append(ProvenanceEntry("phones", "resume", "extracted"))
        if skills: provenances.append(ProvenanceEntry("skills", "resume", "extracted"))
        if experiences: provenances.append(ProvenanceEntry("experience", "resume", "extracted"))
        if educations: provenances.append(ProvenanceEntry("education", "resume", "extracted"))
            
        return CandidateRecord(str(uuid.uuid4()), full_name, emails, phones, None, {}, None, skills, experiences, educations, provenances)
    except Exception as e:
        print(f"Error extracting resume: {e}")
        return CandidateRecord(str(uuid.uuid4()), None, [], [], None, {}, None, [], [], [], [])
