from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from ..models.paper import Paper
from ..models.comparison import ComparisonResult, ComparisonItem
from ..schemas.comparison import ComparisonResultCreate, ComparisonItemCreate
from .ai_service import AIService


class ComparisonService:
    def __init__(self, db: Session, ai_service: Optional[AIService] = None):
        self.db = db
        self.ai_service = ai_service or AIService(db=db)

    def compare_papers(self, paper_ids: List[int], comparison_type: str = "comprehensive") -> ComparisonResult:
        if not paper_ids or len(paper_ids) < 2:
            raise ValueError("At least 2 papers are required for comparison")

        papers = []
        for paper_id in paper_ids:
            paper = self.db.query(Paper).filter(Paper.id == paper_id).first()
            if not paper:
                raise ValueError(f"Paper with id {paper_id} not found")
            papers.append(paper)

        if not self.ai_service.is_available():
            raise ValueError("AI service is not available. Please configure OpenAI API key.")

        papers_data = []
        for paper in papers:
            papers_data.append({
                "id": paper.id,
                "title": paper.title,
                "authors": paper.authors,
                "publication_year": paper.publication_year,
                "abstract": paper.abstract,
                "text": paper.full_text
            })

        comparison_result = self.ai_service.compare_papers(papers_data, comparison_type)

        result_create = ComparisonResultCreate(
            name=f"{len(papers)}篇论文对比分析 - {comparison_type}",
            comparison_type=comparison_type,
            papers_count=len(papers),
            overview=comparison_result.get("overview", ""),
            similarities=comparison_result.get("similarities", []),
            differences=comparison_result.get("differences", []),
            methodologies_comparison=comparison_result.get("methodologies_comparison"),
            results_comparison=comparison_result.get("results_comparison"),
            contributions_comparison=comparison_result.get("contributions_comparison"),
            research_gaps=comparison_result.get("research_gaps", []),
            future_research_directions=comparison_result.get("future_research_directions")
        )

        db_result = ComparisonResult(**result_create.model_dump())
        self.db.add(db_result)
        self.db.commit()
        self.db.refresh(db_result)

        for paper in papers:
            item_create = ComparisonItemCreate(
                paper_id=paper.id,
                paper_title=paper.title,
                paper_authors=paper.authors,
                paper_year=paper.publication_year
            )

            db_item = ComparisonItem(**item_create.model_dump(), comparison_result_id=db_result.id)
            self.db.add(db_item)

        self.db.commit()
        self.db.refresh(db_result)

        return db_result

    def generate_literature_review(self, paper_ids: List[int]) -> ComparisonResult:
        if not paper_ids or len(paper_ids) < 2:
            raise ValueError("At least 2 papers are required for literature review")

        papers = []
        for paper_id in paper_ids:
            paper = self.db.query(Paper).filter(Paper.id == paper_id).first()
            if not paper:
                raise ValueError(f"Paper with id {paper_id} not found")
            papers.append(paper)

        if not self.ai_service.is_available():
            raise ValueError("AI service is not available. Please configure OpenAI API key.")

        papers_data = []
        for paper in papers:
            papers_data.append({
                "id": paper.id,
                "title": paper.title,
                "authors": paper.authors,
                "publication_year": paper.publication_year,
                "abstract": paper.abstract,
                "text": paper.full_text
            })

        review_result = self.ai_service.generate_literature_review(papers_data)

        result_create = ComparisonResultCreate(
            name=f"文献综述 - {len(papers)}篇论文",
            comparison_type="literature_review",
            papers_count=len(papers),
            overview=review_result.get("overview", ""),
            research_gaps=review_result.get("research_gaps", []),
            future_research_directions=review_result.get("future_research_directions")
        )

        db_result = ComparisonResult(**result_create.model_dump())
        self.db.add(db_result)
        self.db.commit()
        self.db.refresh(db_result)

        for paper in papers:
            item_create = ComparisonItemCreate(
                paper_id=paper.id,
                paper_title=paper.title,
                paper_authors=paper.authors,
                paper_year=paper.publication_year
            )

            db_item = ComparisonItem(**item_create.model_dump(), comparison_result_id=db_result.id)
            self.db.add(db_item)

        self.db.commit()
        self.db.refresh(db_result)

        return db_result

    def get_comparison_result(self, result_id: int) -> Optional[ComparisonResult]:
        return self.db.query(ComparisonResult).filter(ComparisonResult.id == result_id).first()

    def get_all_comparison_results(self, skip: int = 0, limit: int = 100) -> List[ComparisonResult]:
        return self.db.query(ComparisonResult).offset(skip).limit(limit).all()

    def delete_comparison_result(self, result_id: int) -> bool:
        db_result = self.get_comparison_result(result_id)
        if db_result:
            for item in db_result.items:
                self.db.delete(item)

            self.db.delete(db_result)
            self.db.commit()
            return True
        return False

    def get_paper_comparisons(self, paper_id: int, skip: int = 0, limit: int = 100) -> List[ComparisonResult]:
        return self.db.query(ComparisonResult).join(
            ComparisonItem,
            ComparisonItem.comparison_result_id == ComparisonResult.id
        ).filter(
            ComparisonItem.paper_id == paper_id
        ).offset(skip).limit(limit).all()
