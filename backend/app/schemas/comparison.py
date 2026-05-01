from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ComparisonItemBase(BaseModel):
    paper_id: int
    paper_title: Optional[str] = None
    paper_authors: Optional[str] = None
    paper_year: Optional[int] = None
    objectives: Optional[str] = None
    methodology: Optional[str] = None
    key_results: Optional[str] = None
    unique_contributions: Optional[str] = None
    limitations: Optional[str] = None
    position_in_landscape: Optional[str] = None


class ComparisonItemCreate(ComparisonItemBase):
    pass


class ComparisonItemResponse(ComparisonItemBase):
    id: int
    comparison_result_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ComparisonResultBase(BaseModel):
    name: str
    comparison_type: str = "multi_paper"
    papers_count: int = 0
    overview: Optional[str] = None
    similarities: Optional[List[str]] = None
    differences: Optional[List[str]] = None
    methodologies_comparison: Optional[str] = None
    results_comparison: Optional[str] = None
    contributions_comparison: Optional[str] = None
    research_gaps: Optional[List[str]] = None
    future_research_directions: Optional[str] = None


class ComparisonResultCreate(ComparisonResultBase):
    pass


class ComparisonResultResponse(ComparisonResultBase):
    id: int
    items: List[ComparisonItemResponse] = []
    created_at: datetime

    class Config:
        from_attributes = True


class ComparisonRequest(BaseModel):
    paper_ids: List[int]
    comparison_type: str = "comprehensive"
    focus_areas: Optional[List[str]] = None
    generate_overview: bool = True
