from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LLMProviderBase(BaseModel):
    name: str
    display_name: Optional[str] = None
    base_url: str
    api_key: Optional[str] = None
    default_model: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True
    is_default: bool = False


class LLMProviderCreate(LLMProviderBase):
    pass


class LLMProviderUpdate(BaseModel):
    display_name: Optional[str] = None
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    default_model: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None


class LLMProviderResponse(BaseModel):
    id: int
    name: str
    display_name: str
    base_url: str
    api_key: Optional[str] = None
    default_model: Optional[str] = None
    description: Optional[str] = None
    is_active: bool
    is_default: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LLMProviderTestRequest(BaseModel):
    test_message: str = "Hello, please respond with a simple greeting."


class LLMProviderTestResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    error: Optional[str] = None
