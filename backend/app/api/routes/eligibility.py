from fastapi import APIRouter

from app.core.config import load_schemes
from app.schemas.profile import UserProfile
from app.schemas.result import MatchResponse
from app.services.rules_engine import match_schemes

router = APIRouter(prefix="/eligibility", tags=["eligibility"])


@router.post("/check", response_model=MatchResponse)
def check_eligibility(profile: UserProfile) -> MatchResponse:
    return match_schemes(load_schemes(), profile)
