from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DieselEntries(BaseModel):
    vehicle_id: int
    entry_date: str
    liters_filled: float
    rate_per_liter: float
    total_amount: float
    pump_station: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDieselEntries(BaseModel):
    vehicle_id: int
    entry_date: str
    liters_filled: float
    rate_per_liter: float
    total_amount: float
    pump_station: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Parties(BaseModel):
    party_name: str
    party_code: str
    contact_person: Optional[str]=None
    contact_phone: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadParties(BaseModel):
    party_name: str
    party_code: str
    contact_person: Optional[str]=None
    contact_phone: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TripEntries(BaseModel):
    vehicle_id: int
    trip_date: str
    driver_name: str
    route_from: str
    route_to: str
    freight_amount: Optional[float]=None
    trip_status: str
    remarks: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTripEntries(BaseModel):
    vehicle_id: int
    trip_date: str
    driver_name: str
    route_from: str
    route_to: str
    freight_amount: Optional[float]=None
    trip_status: str
    remarks: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Vehicles(BaseModel):
    party_id: int
    vehicle_number: str
    vehicle_type: str
    driver_name: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadVehicles(BaseModel):
    party_id: int
    vehicle_number: str
    vehicle_type: str
    driver_name: Optional[str]=None
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostDieselEntries(BaseModel):
    vehicle_id: int = Field(...)
    entry_date: str = Field(..., max_length=100)
    liters_filled: Any = Field(...)
    rate_per_liter: Any = Field(...)
    total_amount: Any = Field(...)
    pump_station: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostParties(BaseModel):
    party_name: str = Field(..., max_length=150)
    party_code: str = Field(..., max_length=20)
    contact_person: Optional[str]=None
    contact_phone: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPartiesId(BaseModel):
    id: str = Field(..., max_length=100)
    party_name: str = Field(..., max_length=150)
    party_code: str = Field(..., max_length=20)
    contact_person: Optional[str]=None
    contact_phone: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDieselEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    vehicle_id: Union[int, float] = Field(...)
    entry_date: str = Field(..., max_length=100)
    liters_filled: Any = Field(...)
    rate_per_liter: Any = Field(...)
    total_amount: Any = Field(...)
    pump_station: Optional[str]=None
    remarks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostTripEntries(BaseModel):
    vehicle_id: Union[int, float] = Field(...)
    trip_date: str = Field(..., max_length=100)
    driver_name: str = Field(..., max_length=100)
    route_from: str = Field(..., max_length=100)
    route_to: str = Field(..., max_length=100)
    freight_amount: Optional[Any]=None
    trip_status: str = Field(..., max_length=20)
    remarks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTripEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    vehicle_id: Union[int, float] = Field(...)
    trip_date: str = Field(..., max_length=100)
    driver_name: str = Field(..., max_length=100)
    route_from: str = Field(..., max_length=100)
    route_to: str = Field(..., max_length=100)
    freight_amount: Optional[Any]=None
    trip_status: str = Field(..., max_length=20)
    remarks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVehicles(BaseModel):
    party_id: Union[int, float] = Field(...)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_type: str = Field(..., max_length=30)
    driver_name: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehiclesId(BaseModel):
    id: str = Field(..., max_length=100)
    party_id: Union[int, float] = Field(...)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_type: str = Field(..., max_length=30)
    driver_name: Optional[str]=None
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDieselEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_diesel_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPartiesIdQueryParams(BaseModel):
    """Query parameter validation for get_parties_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePartiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_parties_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDieselEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_diesel_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTripEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_trip_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTripEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_trip_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVehiclesIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
