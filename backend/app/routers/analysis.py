from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.paper import PaperSummaryResponse, PaperAnalysisResponse
from ..services.paper_service import PaperService
from ..services.ai_service import AIService

router = APIRouter()


def get_paper_service(db: Session = Depends(get_db)) -> PaperService:
    return PaperService(db)


@router.post("/summarize/{paper_id}", response_model=PaperSummaryResponse)
def generate_summary(
    paper_id: int,
    summary_type: str = Query("standard", description="Summary type: standard, detailed, structured"),
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    if not paper.full_text:
        raise HTTPException(status_code=400, detail="Paper has no text content")

    try:
        summary = service.generate_summary(paper_id, summary_type)
        if not summary:
            raise HTTPException(status_code=500, detail="Failed to generate summary")
        return summary
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")


@router.post("/analyze/{paper_id}", response_model=PaperAnalysisResponse)
def analyze_paper(
    paper_id: int,
    analysis_type: str = Query("deep", description="Analysis type: deep, methodology, contribution"),
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    if not paper.full_text:
        raise HTTPException(status_code=400, detail="Paper has no text content")

    try:
        analysis = service.analyze_paper(paper_id, analysis_type)
        if not analysis:
            raise HTTPException(status_code=500, detail="Failed to analyze paper")
        return analysis
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing paper: {str(e)}")


@router.get("/status")
def get_ai_status(db: Session = Depends(get_db)):
    ai_service = AIService(db=db)
    provider_info = ai_service.get_current_provider()
    return {
        "available": ai_service.is_available(),
        "provider": provider_info,
        "model": provider_info.get("default_model", "Not configured") if provider_info else "Not configured"
    }
