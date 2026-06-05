from fastapi import APIRouter
from models.analysis_model import AnalysisModel

router = APIRouter()


@router.post("/analyse")
async def analyse(data: AnalysisModel):

    return {
        "message": "Analysis complete",
        "result": data
    }