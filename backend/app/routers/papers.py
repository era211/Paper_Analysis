from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
from ..database import get_db
from ..schemas.paper import (
    PaperResponse, PaperCreate, PaperUpdate,
    PaperSummaryResponse, PaperAnalysisResponse
)
from ..services.paper_service import PaperService
from ..config import settings

router = APIRouter()


def get_paper_service(db: Session = Depends(get_db)) -> PaperService:
    return PaperService(db)


@router.post("/upload", response_model=PaperResponse, status_code=201)
async def upload_paper(
    file: UploadFile = File(...),
    service: PaperService = Depends(get_paper_service)
):
    if not file.filename or not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    try:
        paper = await service.upload_paper(file)
        return paper
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading paper: {str(e)}")


@router.get("/", response_model=List[PaperResponse])
def get_papers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: PaperService = Depends(get_paper_service)
):
    return service.get_all_papers(skip=skip, limit=limit)


@router.get("/{paper_id}", response_model=PaperResponse)
def get_paper(
    paper_id: int,
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper


@router.put("/{paper_id}", response_model=PaperResponse)
def update_paper(
    paper_id: int,
    paper_data: PaperUpdate,
    service: PaperService = Depends(get_paper_service)
):
    paper = service.update_paper(paper_id, paper_data.model_dump(exclude_unset=True))
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper


@router.delete("/{paper_id}", status_code=204)
def delete_paper(
    paper_id: int,
    service: PaperService = Depends(get_paper_service)
):
    if not service.delete_paper(paper_id):
        raise HTTPException(status_code=404, detail="Paper not found")
    return None


@router.get("/{paper_id}/download")
def download_paper(
    paper_id: int,
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    if not paper.file_path or not os.path.exists(paper.file_path):
        raise HTTPException(status_code=404, detail="Paper file not found")

    return FileResponse(
        path=paper.file_path,
        media_type="application/pdf",
        filename=paper.file_name or "paper.pdf"
    )


@router.get("/search/", response_model=List[PaperResponse])
def search_papers(
    keyword: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: PaperService = Depends(get_paper_service)
):
    return service.search_papers(keyword, skip=skip, limit=limit)


@router.post("/{paper_id}/summarize", response_model=PaperSummaryResponse, status_code=201)
def generate_summary(
    paper_id: int,
    summary_type: str = Query("standard", description="Summary type: standard, detailed, structured"),
    service: PaperService = Depends(get_paper_service)
):
    try:
        summary = service.generate_summary(paper_id, summary_type)
        if not summary:
            raise HTTPException(status_code=404, detail="Paper not found or has no text")
        return summary
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")


@router.get("/{paper_id}/summary", response_model=Optional[PaperSummaryResponse])
def get_latest_summary(
    paper_id: int,
    summary_type: Optional[str] = Query(None, description="Filter by summary type"),
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    summary = service.get_latest_summary(paper_id, summary_type)
    return summary


@router.post("/{paper_id}/analyze", response_model=PaperAnalysisResponse, status_code=201)
def analyze_paper(
    paper_id: int,
    analysis_type: str = Query("deep", description="Analysis type: deep, methodology, contribution"),
    service: PaperService = Depends(get_paper_service)
):
    try:
        analysis = service.analyze_paper(paper_id, analysis_type)
        if not analysis:
            raise HTTPException(status_code=404, detail="Paper not found or has no text")
        return analysis
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing paper: {str(e)}")


@router.get("/{paper_id}/analysis", response_model=Optional[PaperAnalysisResponse])
def get_latest_analysis(
    paper_id: int,
    analysis_type: Optional[str] = Query(None, description="Filter by analysis type"),
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    analysis = service.get_latest_analysis(paper_id, analysis_type)
    return analysis


@router.post("/{paper_id}/ask")
def ask_question(
    paper_id: int,
    question: str,
    service: PaperService = Depends(get_paper_service)
):
    paper = service.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    try:
        answer = service.ask_question(paper_id, question)
        if answer is None:
            raise HTTPException(status_code=400, detail="Paper has no text content")
        return {"question": question, "answer": answer}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error answering question: {str(e)}")
