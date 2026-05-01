from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.comparison import (
    ComparisonResultResponse, ComparisonRequest
)
from ..services.comparison_service import ComparisonService

router = APIRouter()


def get_comparison_service(db: Session = Depends(get_db)) -> ComparisonService:
    return ComparisonService(db)


@router.post("/compare", response_model=ComparisonResultResponse, status_code=201)
def compare_papers(
    request: ComparisonRequest,
    service: ComparisonService = Depends(get_comparison_service)
):
    if not request.paper_ids or len(request.paper_ids) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 2 paper IDs are required for comparison"
        )

    try:
        result = service.compare_papers(
            paper_ids=request.paper_ids,
            comparison_type=request.comparison_type
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing papers: {str(e)}")


@router.post("/literature-review", response_model=ComparisonResultResponse, status_code=201)
def generate_literature_review(
    paper_ids: List[int] = Body(..., embed=True),
    service: ComparisonService = Depends(get_comparison_service)
):
    if not paper_ids or len(paper_ids) < 2:
        raise HTTPException(
            status_code=400,
            detail="At least 2 paper IDs are required for literature review"
        )

    try:
        result = service.generate_literature_review(paper_ids=paper_ids)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating literature review: {str(e)}")


@router.get("/", response_model=List[ComparisonResultResponse])
def get_all_comparisons(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: ComparisonService = Depends(get_comparison_service)
):
    return service.get_all_comparison_results(skip=skip, limit=limit)


@router.get("/{result_id}", response_model=ComparisonResultResponse)
def get_comparison(
    result_id: int,
    service: ComparisonService = Depends(get_comparison_service)
):
    result = service.get_comparison_result(result_id)
    if not result:
        raise HTTPException(status_code=404, detail="Comparison result not found")
    return result


@router.delete("/{result_id}", status_code=204)
def delete_comparison(
    result_id: int,
    service: ComparisonService = Depends(get_comparison_service)
):
    if not service.delete_comparison_result(result_id):
        raise HTTPException(status_code=404, detail="Comparison result not found")
    return None


@router.get("/paper/{paper_id}", response_model=List[ComparisonResultResponse])
def get_paper_comparisons(
    paper_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: ComparisonService = Depends(get_comparison_service)
):
    return service.get_paper_comparisons(paper_id, skip=skip, limit=limit)
