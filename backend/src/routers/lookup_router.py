from fastapi import APIRouter, HTTPException, Request, status
from loguru import logger

from schemas.lookup_response import NameLookupRequest, NameLookupResponse
from services.lookup_service import LookupService
from services.providers.base import DecisionProviderError
from services.validation_service import InvalidNameInputError

router = APIRouter(prefix="/api", tags=["lookup"])


def read_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip.strip()
    return request.client.host if request.client else "unknown"


@router.post("/lookup", response_model=NameLookupResponse)
def lookup_personal_name(
    payload: NameLookupRequest,
    request: Request,
) -> NameLookupResponse:
    service: LookupService = request.app.state.lookup_service
    client_ip = read_client_ip(request)
    try:
        return service.lookup_name(payload.name)
    except InvalidNameInputError as error:
        logger.warning("lookup invalid_input client_ip={} reason={}", client_ip, error)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(error),
        ) from error
    except DecisionProviderError as error:
        logger.error("lookup provider_error client_ip={} error={}", client_ip, error)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The prediction model could not complete this request. Please try again.",
        ) from error
