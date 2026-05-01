from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Body, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.settings import (
    LLMProviderResponse, LLMProviderCreate, LLMProviderUpdate,
    LLMProviderTestRequest, LLMProviderTestResponse
)
from ..services.settings_service import SettingsService

router = APIRouter()


def get_settings_service(db: Session = Depends(get_db)) -> SettingsService:
    service = SettingsService(db)
    service.init_default_providers()
    return service


@router.get("/providers", response_model=List[LLMProviderResponse])
def get_all_providers(
    include_inactive: bool = Query(False, description="是否包含非活跃的提供商"),
    service: SettingsService = Depends(get_settings_service)
):
    return service.get_all_providers(include_inactive=include_inactive)


@router.get("/providers/{provider_id}", response_model=LLMProviderResponse)
def get_provider(
    provider_id: int,
    service: SettingsService = Depends(get_settings_service)
):
    provider = service.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.get("/providers/default", response_model=Optional[LLMProviderResponse])
def get_default_provider(
    service: SettingsService = Depends(get_settings_service)
):
    provider = service.get_default_provider()
    return provider


@router.post("/providers", response_model=LLMProviderResponse, status_code=201)
def create_provider(
    provider_data: LLMProviderCreate,
    service: SettingsService = Depends(get_settings_service)
):
    try:
        return service.create_provider(provider_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/providers/{provider_id}", response_model=LLMProviderResponse)
def update_provider(
    provider_id: int,
    provider_data: LLMProviderUpdate,
    service: SettingsService = Depends(get_settings_service)
):
    provider = service.update_provider(provider_id, provider_data)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.delete("/providers/{provider_id}", status_code=204)
def delete_provider(
    provider_id: int,
    service: SettingsService = Depends(get_settings_service)
):
    if not service.delete_provider(provider_id):
        raise HTTPException(status_code=404, detail="Provider not found")
    return None


@router.put("/providers/{provider_id}/set-default", response_model=LLMProviderResponse)
def set_default_provider(
    provider_id: int,
    service: SettingsService = Depends(get_settings_service)
):
    provider = service.set_default_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.post("/providers/test", response_model=LLMProviderTestResponse)
def test_provider(
    base_url: str = Body(..., embed=True),
    api_key: Optional[str] = Body(None, embed=True),
    model: Optional[str] = Body(None, embed=True),
    test_message: str = Body("Hello, please respond with a simple greeting.", embed=True),
    service: SettingsService = Depends(get_settings_service)
):
    result = service.test_provider_connection(
        base_url=base_url,
        api_key=api_key,
        model=model,
        test_message=test_message
    )
    return LLMProviderTestResponse(**result)


@router.post("/providers/{provider_id}/test", response_model=LLMProviderTestResponse)
def test_existing_provider(
    provider_id: int,
    test_message: str = Body("Hello, please respond with a simple greeting.", embed=True),
    service: SettingsService = Depends(get_settings_service)
):
    provider = service.get_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")

    if not provider.api_key:
        raise HTTPException(status_code=400, detail="Provider has no API key configured")

    result = service.test_provider_connection(
        base_url=provider.base_url,
        api_key=provider.api_key,
        model=provider.default_model,
        test_message=test_message
    )
    return LLMProviderTestResponse(**result)
