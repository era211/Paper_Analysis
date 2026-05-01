from .papers import router as papers_router
from .analysis import router as analysis_router
from .comparison import router as comparison_router

router = papers_router

__all__ = ["papers_router", "analysis_router", "comparison_router"]
