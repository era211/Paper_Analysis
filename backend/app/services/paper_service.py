import os
import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import UploadFile
from ..models.paper import Paper, PaperSummary, PaperAnalysis
from ..schemas.paper import PaperCreate, PaperSummaryCreate, PaperAnalysisCreate
from .pdf_parser import PDFParser
from .ai_service import AIService
from ..config import settings


class PaperService:
    def __init__(self, db: Session, pdf_parser: Optional[PDFParser] = None, ai_service: Optional[AIService] = None):
        self.db = db
        self.pdf_parser = pdf_parser or PDFParser()
        self.ai_service = ai_service or AIService(db=db)

    async def upload_paper(self, file: UploadFile) -> Paper:
        upload_dir = settings.upload_dir
        os.makedirs(upload_dir, exist_ok=True)

        file_extension = os.path.splitext(file.filename)[1] if file.filename else ".pdf"
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)

        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        parsed_data = self.pdf_parser.parse(file_path)
        text = self.pdf_parser.clean_text(parsed_data["text"])
        metadata = parsed_data["metadata"]
        structured_info = self.pdf_parser.extract_structured_info(text, metadata)

        paper_create = PaperCreate(
            title=structured_info["title"] or metadata.get("title") or file.filename,
            authors=structured_info["authors"] or metadata.get("author"),
            publication_year=None,
            publication_source=None,
            abstract=structured_info["abstract"],
            keywords=structured_info["keywords"] or metadata.get("keywords"),
            file_path=file_path,
            file_name=file.filename,
            full_text=text
        )

        db_paper = Paper(**paper_create.model_dump())
        self.db.add(db_paper)
        self.db.commit()
        self.db.refresh(db_paper)

        return db_paper

    def get_paper(self, paper_id: int) -> Optional[Paper]:
        return self.db.query(Paper).filter(Paper.id == paper_id).first()

    def get_all_papers(self, skip: int = 0, limit: int = 100) -> List[Paper]:
        return self.db.query(Paper).offset(skip).limit(limit).all()

    def update_paper(self, paper_id: int, paper_data: Dict[str, Any]) -> Optional[Paper]:
        db_paper = self.get_paper(paper_id)
        if db_paper:
            for key, value in paper_data.items():
                if hasattr(db_paper, key) and value is not None:
                    setattr(db_paper, key, value)
            self.db.commit()
            self.db.refresh(db_paper)
        return db_paper

    def delete_paper(self, paper_id: int) -> bool:
        db_paper = self.get_paper(paper_id)
        if db_paper:
            if db_paper.file_path and os.path.exists(db_paper.file_path):
                os.remove(db_paper.file_path)

            self.db.delete(db_paper)
            self.db.commit()
            return True
        return False

    def generate_summary(self, paper_id: int, summary_type: str = "standard") -> Optional[PaperSummary]:
        db_paper = self.get_paper(paper_id)
        if not db_paper or not db_paper.full_text:
            return None

        if not self.ai_service.is_available():
            raise ValueError("AI service is not available. Please configure OpenAI API key.")

        summary_data = self.ai_service.generate_summary(db_paper.full_text, summary_type)

        summary_create = PaperSummaryCreate(
            paper_id=paper_id,
            summary_type=summary_type,
            content=summary_data.get("content", ""),
            key_points=summary_data.get("key_points", []),
            research_objectives=summary_data.get("research_objectives"),
            methodology=summary_data.get("methodology"),
            results=summary_data.get("results"),
            conclusions=summary_data.get("conclusions")
        )

        db_summary = PaperSummary(**summary_create.model_dump())
        self.db.add(db_summary)
        self.db.commit()
        self.db.refresh(db_summary)

        return db_summary

    def get_latest_summary(self, paper_id: int, summary_type: str = None) -> Optional[PaperSummary]:
        query = self.db.query(PaperSummary).filter(PaperSummary.paper_id == paper_id)
        if summary_type:
            query = query.filter(PaperSummary.summary_type == summary_type)
        return query.order_by(PaperSummary.created_at.desc()).first()

    def analyze_paper(self, paper_id: int, analysis_type: str = "deep") -> Optional[PaperAnalysis]:
        db_paper = self.get_paper(paper_id)
        if not db_paper or not db_paper.full_text:
            return None

        if not self.ai_service.is_available():
            raise ValueError("AI service is not available. Please configure OpenAI API key.")

        analysis_data = self.ai_service.analyze_paper(db_paper.full_text, analysis_type)

        analysis_create = PaperAnalysisCreate(
            paper_id=paper_id,
            analysis_type=analysis_type,
            content=analysis_data.get("content", ""),
            structure_analysis=analysis_data.get("structure_analysis"),
            methodology_analysis=analysis_data.get("methodology_analysis"),
            contribution_analysis=analysis_data.get("contribution_analysis"),
            limitations_analysis=analysis_data.get("limitations_analysis"),
            future_directions=analysis_data.get("future_directions"),
            technical_terms=analysis_data.get("technical_terms")
        )

        db_analysis = PaperAnalysis(**analysis_create.model_dump())
        self.db.add(db_analysis)
        self.db.commit()
        self.db.refresh(db_analysis)

        return db_analysis

    def get_latest_analysis(self, paper_id: int, analysis_type: str = None) -> Optional[PaperAnalysis]:
        query = self.db.query(PaperAnalysis).filter(PaperAnalysis.paper_id == paper_id)
        if analysis_type:
            query = query.filter(PaperAnalysis.analysis_type == analysis_type)
        return query.order_by(PaperAnalysis.created_at.desc()).first()

    def search_papers(self, keyword: str, skip: int = 0, limit: int = 100) -> List[Paper]:
        return self.db.query(Paper).filter(
            (Paper.title.ilike(f"%{keyword}%")) |
            (Paper.authors.ilike(f"%{keyword}%")) |
            (Paper.abstract.ilike(f"%{keyword}%")) |
            (Paper.keywords.ilike(f"%{keyword}%"))
        ).offset(skip).limit(limit).all()

    def ask_question(self, paper_id: int, question: str) -> Optional[str]:
        db_paper = self.get_paper(paper_id)
        if not db_paper or not db_paper.full_text:
            return None

        if not self.ai_service.is_available():
            raise ValueError("AI service is not available. Please configure OpenAI API key.")

        return self.ai_service.answer_question(question, db_paper.full_text)
