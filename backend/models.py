from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
import datetime
from .database import Base

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    linkedin_url = Column(String)
    current_company = Column(String)
    title = Column(String)
    processing_status = Column(String, default="pending") # pending, processed, failed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    recruiter_record = relationship("RecruiterRecord", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    resume_record = relationship("ResumeRecord", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    linkedin_record = relationship("LinkedInRecord", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    canonical_profile = relationship("CanonicalProfile", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    provenances = relationship("Provenance", back_populates="candidate", cascade="all, delete-orphan")

class RecruiterRecord(Base):
    __tablename__ = "recruiter_records"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), unique=True)
    raw_data = Column(JSON)
    
    candidate = relationship("Candidate", back_populates="recruiter_record")

class ResumeRecord(Base):
    __tablename__ = "resume_records"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), unique=True)
    filename = Column(String)
    raw_text = Column(String)
    parsed_data = Column(JSON) # Extracted fields

    candidate = relationship("Candidate", back_populates="resume_record")

class LinkedInRecord(Base):
    __tablename__ = "linkedin_records"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), unique=True)
    filename = Column(String)
    raw_json = Column(JSON)

    candidate = relationship("Candidate", back_populates="linkedin_record")

class CanonicalProfile(Base):
    __tablename__ = "canonical_profiles"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), unique=True)
    profile_data = Column(JSON)
    warnings = Column(JSON)
    is_valid = Column(Integer) # 1 for True, 0 for False

    candidate = relationship("Candidate", back_populates="canonical_profile")

class Provenance(Base):
    __tablename__ = "provenances"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    field = Column(String)
    source = Column(String)
    method = Column(String)
    
    candidate = relationship("Candidate", back_populates="provenances")
