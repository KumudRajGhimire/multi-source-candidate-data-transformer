from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from datetime import datetime

class ProvenanceBase(BaseModel):
    field: str
    source: str
    method: str

class ProvenanceSchema(ProvenanceBase):
    id: int
    candidate_id: int

    class Config:
        from_attributes = True

class CanonicalProfileSchema(BaseModel):
    id: int
    candidate_id: int
    profile_data: Optional[Dict[str, Any]]
    warnings: Optional[List[Dict[str, Any]]]
    is_valid: Optional[int]

    class Config:
        from_attributes = True

class CandidateBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    current_company: Optional[str] = None
    title: Optional[str] = None

class CandidateSchema(CandidateBase):
    id: int
    processing_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class CandidateDetailSchema(CandidateSchema):
    canonical_profile: Optional[CanonicalProfileSchema] = None
    provenances: List[ProvenanceSchema] = []
    
    class Config:
        from_attributes = True

class UploadResponse(BaseModel):
    message: str
    count: int
