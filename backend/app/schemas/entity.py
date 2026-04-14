from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class EntityCreate(BaseModel):
    model_config = {"protected_namespaces": ()}
    original_name: str
    display_name: Optional[str] = None
    model_type: str
    ownership_type: str = "PERCENT_BASED"
    currency_factor: str = "USD"
    custodian: Optional[str] = None
    account_number: Optional[str] = None
    asset_class: Optional[str] = None
    region: Optional[str] = None


class EntityUpdate(BaseModel):
    model_config = {"protected_namespaces": ()}
    original_name: Optional[str] = None
    display_name: Optional[str] = None
    model_type: Optional[str] = None
    currency_factor: Optional[str] = None
    custodian: Optional[str] = None
    is_active: Optional[bool] = None


class EntityResponse(BaseModel):
    model_config = {"from_attributes": True, "protected_namespaces": ()}
    id: str
    original_name: str
    display_name: Optional[str]
    model_type: str
    ownership_type: str
    currency_factor: str
    custodian: Optional[str]
    account_number: Optional[str]
    asset_class: Optional[str]
    region: Optional[str]
    is_active: bool
    created_at: datetime
    modified_at: datetime

    model_config = {"from_attributes": True}


class PositionCreate(BaseModel):
    owner_entity_id: str
    owned_entity_id: str
    ownership_percentage: float = 100.0
    value: Optional[float] = None
    currency: str = "USD"
    inception_date: Optional[str] = None


class PositionResponse(BaseModel):
    id: str
    owner_entity_id: str
    owned_entity_id: str
    ownership_percentage: float
    value: Optional[float]
    currency: str
    is_active: bool

    model_config = {"from_attributes": True}
