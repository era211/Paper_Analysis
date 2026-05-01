from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class PaperBase(BaseModel):
    title: Optional[str] = None
    authors: Optional[str] = None
    publication_year: Optional[int] = None
    publication_source: Optional[str] = None
    abstract: Optional[str] = None
    keywords: Optional[str] = None
    file_name: Optional[str] = None


class PaperCreate(PaperBase):
    file_path: str
    full_text: Optional[str] = None


class PaperUpdate(PaperBase):
    full_text: Optional[str] = None


class PaperResponse(PaperBase):
    id: int
    file_path: str
    full_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaperSummaryBase(BaseModel):
    paper_id: int
    summary_type: str = "standard"
    content: str
    key_points: Optional[List[str]] = None
    research_objectives: Optional[str] = None
    methodology: Optional[str] = None
    results: Optional[str] = None
    conclusions: Optional[str] = None


class PaperSummaryCreate(PaperSummaryBase):
    pass


class PaperSummaryResponse(PaperSummaryBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class PaperAnalysisBase(BaseModel):
    paper_id: int
    analysis_type: str = "deep"
    content: str
    structure_analysis: Optional[Dict[str, Any]] = None
    methodology_analysis: Optional[str] = None
    contribution_analysis: Optional[str] = None
    limitations_analysis: Optional[str] = None
    future_directions: Optional[str] = None
    technical_terms: Optional[List[Dict[str, str]]] = None


class PaperAnalysisCreate(PaperAnalysisBase):
    pass


class PaperAnalysisResponse(PaperAnalysisBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
