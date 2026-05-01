from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), index=True)
    authors = Column(String(1000))
    publication_year = Column(Integer)
    publication_source = Column(String(200))
    abstract = Column(Text)
    keywords = Column(String(500))
    file_path = Column(String(500))
    file_name = Column(String(200))
    full_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    summaries = relationship("PaperSummary", back_populates="paper")
    analyses = relationship("PaperAnalysis", back_populates="paper")
    comparison_items = relationship("ComparisonItem", back_populates="paper")


class PaperSummary(Base):
    __tablename__ = "paper_summaries"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"))
    summary_type = Column(String(50))
    content = Column(Text)
    key_points = Column(JSON)
    research_objectives = Column(Text)
    methodology = Column(Text)
    results = Column(Text)
    conclusions = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    paper = relationship("Paper", back_populates="summaries")


class PaperAnalysis(Base):
    __tablename__ = "paper_analyses"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"))
    analysis_type = Column(String(50))
    content = Column(Text)
    structure_analysis = Column(JSON)
    methodology_analysis = Column(Text)
    contribution_analysis = Column(Text)
    limitations_analysis = Column(Text)
    future_directions = Column(Text)
    technical_terms = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    paper = relationship("Paper", back_populates="analyses")
