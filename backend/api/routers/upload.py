from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.orm import Session
import csv
import io
import zipfile
import json
import re
import os
from typing import List, Optional
import fitz
import pandas as pd

from ...database import get_db
from ...models import Candidate, RecruiterRecord, ResumeRecord, LinkedInRecord

router = APIRouter()


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize CSV/Excel column names to lowercase, stripped, underscored."""
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
    return df


@router.post("/recruiter")
async def upload_recruiter(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload a CSV or Excel file.")
    
    content = await file.read()
    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        else:
            df = pd.read_excel(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {e}")
        
    df = _normalize_columns(df)
    df = df.fillna("")
    
    count = 0
    for _, row in df.iterrows():
        row_dict = row.to_dict()
        email = str(row_dict.get("email", "")).strip().lower()
        if not email:
            continue
        
        candidate = db.query(Candidate).filter(Candidate.email == email).first()
        if not candidate:
            candidate = Candidate(
                name=str(row_dict.get("name", "")).strip(),
                email=email,
                phone=str(row_dict.get("phone", "")).strip(),
                linkedin_url=str(row_dict.get("linkedin_url", row_dict.get("url", ""))).strip(),
                current_company=str(row_dict.get("current_company", "")).strip(),
                title=str(row_dict.get("title", "")).strip()
            )
            db.add(candidate)
            db.flush()
        else:
            # Update existing candidate fields if they were empty
            if not candidate.name or candidate.name == "Unknown":
                candidate.name = str(row_dict.get("name", "")).strip() or candidate.name
            if not candidate.phone:
                candidate.phone = str(row_dict.get("phone", "")).strip()
            if not candidate.current_company:
                candidate.current_company = str(row_dict.get("current_company", "")).strip()
            if not candidate.title:
                candidate.title = str(row_dict.get("title", "")).strip()
        
        recruiter_record = db.query(RecruiterRecord).filter(RecruiterRecord.candidate_id == candidate.id).first()
        if not recruiter_record:
            recruiter_record = RecruiterRecord(candidate_id=candidate.id, raw_data=row_dict)
            db.add(recruiter_record)
        else:
            recruiter_record.raw_data = row_dict
        count += 1

    db.commit()
    return {"message": f"Recruiter data uploaded successfully ({count} candidates)", "count": count}

def extract_email_from_filename(filename: str) -> str:
    basename = os.path.basename(filename)
    name_without_ext = os.path.splitext(basename)[0]
    parts = name_without_ext.split('_')
    for part in reversed(parts):
        if '@' in part:
            return part.lower()
    return ""

@router.post("/resumes")
async def upload_resumes(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Please upload a ZIP file.")
    
    content = await file.read()
    count = 0
    
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        for filename in z.namelist():
            if not filename.endswith(".pdf"):
                continue
            
            email = extract_email_from_filename(filename)
            if not email:
                continue
            
            candidate = db.query(Candidate).filter(Candidate.email == email).first()
            if not candidate:
                continue
            
            try:
                with z.open(filename) as f:
                    pdf_bytes = f.read()
                    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                    text = ""
                    for page in pdf_doc:
                        blocks = page.get_text("blocks", sort=True)
                        for b in blocks:
                            if b[6] == 0: # text block
                                text += b[4] + "\n"
                
                resume_record = db.query(ResumeRecord).filter(ResumeRecord.candidate_id == candidate.id).first()
                if not resume_record:
                    resume_record = ResumeRecord(
                        candidate_id=candidate.id,
                        filename=filename,
                        raw_text=text
                    )
                    db.add(resume_record)
                else:
                    resume_record.filename = filename
                    resume_record.raw_text = text
                
                count += 1
            except Exception as e:
                print(f"Failed to parse PDF {filename}: {e}")
                
    db.commit()
    return {"message": f"Resumes uploaded successfully ({count} files)", "count": count}

@router.post("/linkedin")
async def upload_linkedin(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload CSV or Excel.")
    
    content = await file.read()
    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        else:
            df = pd.read_excel(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {e}")
    
    df = _normalize_columns(df)
    df = df.fillna("")
    
    count = 0
    for _, row in df.iterrows():
        row_dict = row.to_dict()
        email = str(row_dict.get("email", "")).strip().lower()
        if not email:
            continue
            
        candidate = db.query(Candidate).filter(Candidate.email == email).first()
        if not candidate:
            candidate = Candidate(name=str(row_dict.get("name", "Unknown")).strip(), email=email)
            db.add(candidate)
            db.flush()
        
        # If a URL column is present, try to load mock JSON for that handle
        linkedin_url = str(row_dict.get("url", row_dict.get("linkedin_url", ""))).strip()
        li_data = row_dict  # default: store the raw row
        
        if linkedin_url:
            candidate.linkedin_url = linkedin_url
            handle_match = re.search(r'linkedin\.com/in/([^/?]+)', linkedin_url)
            handle = handle_match.group(1).lower() if handle_match else None
            
            if handle:
                mock_dir = os.path.join(os.path.dirname(__file__), "..", "..", "mock_data")
                mock_path = os.path.join(mock_dir, f"{handle}.json")
                if os.path.exists(mock_path):
                    try:
                        with open(mock_path, "r", encoding="utf-8") as f:
                            li_data = json.load(f)
                        li_data["email"] = email
                        li_data["linkedin_url"] = linkedin_url
                    except Exception:
                        pass
            
        linkedin_record = db.query(LinkedInRecord).filter(LinkedInRecord.candidate_id == candidate.id).first()
        if not linkedin_record:
            linkedin_record = LinkedInRecord(
                candidate_id=candidate.id,
                filename=file.filename,
                raw_json=li_data
            )
            db.add(linkedin_record)
        else:
            linkedin_record.filename = file.filename
            linkedin_record.raw_json = li_data
            
        count += 1
        
    db.commit()
    return {"message": f"LinkedIn profiles uploaded successfully ({count} profiles)", "count": count}

@router.post("/single")
async def upload_single(
    email: str = Form(...),
    recruiter_file: Optional[UploadFile] = File(None),
    linkedin_url: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    email = email.strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Email is required.")
        
    has_recruiter = recruiter_file is not None and recruiter_file.filename
    has_linkedin = linkedin_url is not None and linkedin_url.strip()
    has_resume = resume_file is not None and resume_file.filename
    
    candidate = db.query(Candidate).filter(Candidate.email == email).first()
    if not candidate:
        candidate = Candidate(name="Unknown", email=email)
        db.add(candidate)
        db.flush()

    mock_dir = os.path.join(os.path.dirname(__file__), "..", "..", "mock_data")

    # 1. Recruiter Data
    if has_recruiter:
        if not recruiter_file.filename.endswith((".csv", ".xlsx", ".xls")):
            raise HTTPException(status_code=400, detail="Recruiter file must be CSV or Excel.")
        content_bytes = await recruiter_file.read()
        try:
            if recruiter_file.filename.endswith(".csv"):
                df = pd.read_csv(io.BytesIO(content_bytes))
            else:
                df = pd.read_excel(io.BytesIO(content_bytes))
            df = _normalize_columns(df)
            df = df.fillna("")
            
            # Find the row that matches the email
            matching = df[df['email'].str.lower().str.strip() == email]
            if matching.empty:
                raise HTTPException(status_code=400, detail="The provided email does not match any records in the uploaded recruiter file.")
                
            row_dict = matching.iloc[0].to_dict()
            
            if row_dict.get("name"): candidate.name = str(row_dict.get("name"))
            if row_dict.get("phone"): candidate.phone = str(row_dict.get("phone"))
            if row_dict.get("current_company"): candidate.current_company = str(row_dict.get("current_company"))
            if row_dict.get("title"): candidate.title = str(row_dict.get("title"))
            
            rec_record = db.query(RecruiterRecord).filter(RecruiterRecord.candidate_id == candidate.id).first()
            if not rec_record:
                rec_record = RecruiterRecord(candidate_id=candidate.id, raw_data=row_dict)
                db.add(rec_record)
            else:
                rec_record.raw_data = row_dict
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse recruiter file: {e}")

    # 2. LinkedIn Data
    if has_linkedin:
        candidate.linkedin_url = linkedin_url
        li_record = db.query(LinkedInRecord).filter(LinkedInRecord.candidate_id == candidate.id).first()
        
        handle_match = re.search(r'linkedin\.com/in/([^/?]+)', linkedin_url)
        handle = handle_match.group(1).lower() if handle_match else None
        
        mock_path = os.path.join(mock_dir, f"{handle}.json") if handle else None
        li_data = {"linkedin_url": linkedin_url, "email": email}
        
        if mock_path and os.path.exists(mock_path):
            try:
                with open(mock_path, "r", encoding="utf-8") as f:
                    li_data = json.load(f)
                li_data["email"] = email
                li_data["linkedin_url"] = linkedin_url
                if candidate.name and candidate.name != "Unknown":
                    li_data["full_name"] = candidate.name
            except Exception:
                pass
                
        if not li_record:
            li_record = LinkedInRecord(candidate_id=candidate.id, filename="uploaded_url", raw_json=li_data)
            db.add(li_record)
        else:
            li_record.raw_json = li_data

    # 3. Resume Data
    if has_resume:
        if not resume_file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Resume file must be a PDF.")
        content_bytes = await resume_file.read()
        try:
            pdf_doc = fitz.open(stream=content_bytes, filetype="pdf")
            pdf_text = ""
            for page in pdf_doc:
                blocks = page.get_text("blocks", sort=True)
                for b in blocks:
                    if b[6] == 0:
                        pdf_text += b[4] + "\n"
                        
            res_record = db.query(ResumeRecord).filter(ResumeRecord.candidate_id == candidate.id).first()
            if not res_record:
                res_record = ResumeRecord(candidate_id=candidate.id, filename=resume_file.filename, raw_text=pdf_text)
                db.add(res_record)
            else:
                res_record.filename = resume_file.filename
                res_record.raw_text = pdf_text
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse PDF resume: {e}")

    db.flush()

    from .candidates import _run_pipeline_for_candidate
    _run_pipeline_for_candidate(db, candidate)
    
    db.commit()
    return {"message": f"Single upload processed successfully for {email}.", "candidate_id": candidate.id}
