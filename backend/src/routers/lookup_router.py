from fastapi import APIRouter, HTTPException, Request, status

from schemas.lookup_response import NameLookupRequest, NameLookupResponse
from services.lookup_service import LookupService
from services.providers.base import DecisionProviderError
from services.validation_service import InvalidNameInputError

router = APIRouter(prefix="/api", tags=["lookup"])


@router.post("/lookup", response_model=NameLookupResponse)
def lookup_personal_name(
    payload: NameLookupRequest,
    request: Request,
) -> NameLookupResponse:
    service: LookupService = request.app.state.lookup_service
    try:
        return service.lookup_name(payload.name)
    except InvalidNameInputError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(error),
        ) from error
    except DecisionProviderError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The prediction model could not complete this request. Please try again.",
        ) from error
