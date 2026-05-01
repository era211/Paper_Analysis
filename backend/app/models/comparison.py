from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..database import Base


class ComparisonResult(Base):
    __tablename__ = "comparison_results"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200))
    comparison_type = Column(String(50))
    papers_count = Column(Integer)
    overview = Column(Text)
    similarities = Column(JSON)
    differences = Column(JSON)
    methodologies_comparison = Column(Text)
    results_comparison = Column(Text)
    contributions_comparison = Column(Text)
    research_gaps = Column(JSON)
    future_research_directions = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    items = relationship("ComparisonItem", back_populates="comparison_result")


class ComparisonItem(Base):
    __tablename__ = "comparison_items"

    id = Column(Integer, primary_key=True, index=True)
    comparison_result_id = Column(Integer, ForeignKey("comparison_results.id"))
    paper_id = Column(Integer, ForeignKey("papers.id"))
    paper_title = Column(String(500))
    paper_authors = Column(String(1000))
    paper_year = Column(Integer)
    objectives = Column(Text)
    methodology = Column(Text)
    key_results = Column(Text)
    unique_contributions = Column(Text)
    limitations = Column(Text)
    position_in_landscape = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    comparison_result = relationship("ComparisonResult", back_populates="items")
    paper = relationship("Paper", back_populates="comparison_items")
