from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from ...database import get_db
from ...models import Candidate, RecruiterRecord, ResumeRecord, LinkedInRecord, CanonicalProfile, Provenance
from ...schemas import CandidateSchema, CandidateDetailSchema
from ...services.pipeline.processor import process_candidate

router = APIRouter()

@router.get("/candidates", response_model=List[CandidateSchema])
def list_candidates(db: Session = Depends(get_db)):
    candidates = db.query(Candidate).order_by(Candidate.created_at.desc()).all()
    return candidates

@router.get("/candidates/{candidate_id}", response_model=CandidateDetailSchema)
def get_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate

@router.delete("/candidates/{candidate_id}")
def delete_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    db.delete(candidate)
    db.commit()
    return {"message": "Candidate deleted successfully"}

def _run_pipeline_for_candidate(db: Session, candidate: Candidate):
    try:
        recruiter = db.query(RecruiterRecord).filter(RecruiterRecord.candidate_id == candidate.id).first()
        resume = db.query(ResumeRecord).filter(ResumeRecord.candidate_id == candidate.id).first()
        linkedin = db.query(LinkedInRecord).filter(LinkedInRecord.candidate_id == candidate.id).first()
        
        recruiter_data = recruiter.raw_data if recruiter else None
        resume_text = resume.raw_text if resume else None
        linkedin_data = linkedin.raw_json if linkedin else None
        
        if not recruiter_data and not resume_text and not linkedin_data:
            candidate.processing_status = "failed"
            return
        
        result = process_candidate(recruiter_data, resume_text, linkedin_data)
        
        # Clear existing profiles and provenances if they exist
        db.query(CanonicalProfile).filter(CanonicalProfile.candidate_id == candidate.id).delete()
        db.query(Provenance).filter(Provenance.candidate_id == candidate.id).delete()
        
        profile = CanonicalProfile(
            candidate_id=candidate.id,
            profile_data=result.get("profile"),
            warnings=result.get("warnings"),
            is_valid=1 if result.get("valid") else 0
        )
        db.add(profile)
        
        for prov in result.get("provenances", []):
            p = Provenance(
                candidate_id=candidate.id,
                field=prov["field"],
                source=prov["source"],
                method=prov["method"]
            )
            db.add(p)
            
        # Always mark as "processed" if the pipeline ran without crashing.
        # The is_valid flag on the profile captures validation issues separately.
        candidate.processing_status = "processed"
        
    except Exception as e:
        import traceback
        print(f"Error processing candidate {candidate.id}: {e}")
        traceback.print_exc()
        candidate.processing_status = "failed"
        
@router.post("/process")
def process_all_candidates(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # Process ALL candidates, not just unprocessed ones, since new data sources
    # may have been uploaded after initial processing.
    candidates = db.query(Candidate).all()
    count = 0
    for candidate in candidates:
        _run_pipeline_for_candidate(db, candidate)
        count += 1
    db.commit()
    return {"message": f"Processed {count} candidates"}

@router.post("/candidates/{candidate_id}/reprocess")
def reprocess_candidate(candidate_id: int, db: Session = Depends(get_db)):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
        
    _run_pipeline_for_candidate(db, candidate)
    db.commit()
    return {"message": "Candidate reprocessed successfully"}
