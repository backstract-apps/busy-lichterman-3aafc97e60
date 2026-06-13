from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtYXJ1ZGhhcmExOUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJhYWQ0YmYzOGVjZDI0MWU4OTczYTEwZTg5ZmU3MjdmMiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJNQVJVREhBUkEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE5NTU3OTYsICJleHBpcnlfdGltZSI6IDE3ODE5NTU3OTZ9iwkhM89CD0eYtU4oztjD4iyS-GG_1yscsA3FlPTNM-Cn6cRaSkIZ4_aD0tnEHEl6aETzjTDrPXo4L2RgpDpVDw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_47074b47b0ae49d9a1a45a6d62b4b1fa",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """EYDctMTMEEpn3FLd7yyuFF1Dno3JubQpL2hnbphx3VU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_vehicles(
    request: Request,
    db: Session,
):

    query = db.query(models.Vehicles)

    vehicles_all = query.all()
    vehicles_all = (
        [new_data.to_dict() for new_data in vehicles_all]
        if vehicles_all
        else vehicles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_all": vehicles_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_diesel_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.DieselEntries)

    diesel_entries_all = query.all()
    diesel_entries_all = (
        [new_data.to_dict() for new_data in diesel_entries_all]
        if diesel_entries_all
        else diesel_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diesel_entries_all": diesel_entries_all},
    }
    return res


async def get_diesel_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DieselEntries)
    query = query.filter(and_(models.DieselEntries.id == id))

    diesel_entries_one = query.first()

    diesel_entries_one = (
        (
            diesel_entries_one.to_dict()
            if hasattr(diesel_entries_one, "to_dict")
            else vars(diesel_entries_one)
        )
        if diesel_entries_one
        else diesel_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diesel_entries_one": diesel_entries_one},
    }
    return res


async def post_diesel_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostDieselEntries,
):
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    entry_date: str = convert_to_datetime(raw_data.entry_date)
    liters_filled: float = raw_data.liters_filled
    rate_per_liter: float = raw_data.rate_per_liter
    total_amount: float = raw_data.total_amount
    pump_station: str = raw_data.pump_station
    remarks: str = raw_data.remarks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "remarks": remarks,
        "entry_date": entry_date,
        "vehicle_id": vehicle_id,
        "pump_station": pump_station,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "liters_filled": liters_filled,
        "rate_per_liter": rate_per_liter,
    }
    new_diesel_entries = models.DieselEntries(**record_to_be_added)
    db.add(new_diesel_entries)
    db.commit()
    db.refresh(new_diesel_entries)
    diesel_entries_inserted_record = new_diesel_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diesel_entries_inserted_record": diesel_entries_inserted_record},
    }
    return res


async def get_parties(
    request: Request,
    db: Session,
):

    query = db.query(models.Parties)

    parties_all = query.all()
    parties_all = (
        [new_data.to_dict() for new_data in parties_all] if parties_all else parties_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parties_all": parties_all},
    }
    return res


async def get_parties_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Parties)
    query = query.filter(and_(models.Parties.id == id))

    parties_one = query.first()

    parties_one = (
        (
            parties_one.to_dict()
            if hasattr(parties_one, "to_dict")
            else vars(parties_one)
        )
        if parties_one
        else parties_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parties_one": parties_one},
    }
    return res


async def post_parties(
    request: Request,
    db: Session,
    raw_data: schemas.PostParties,
):
    party_name: str = raw_data.party_name
    party_code: str = raw_data.party_code
    contact_person: str = raw_data.contact_person
    contact_phone: str = raw_data.contact_phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "party_code": party_code,
        "party_name": party_name,
        "contact_phone": contact_phone,
        "created_at_dt": created_at_dt,
        "contact_person": contact_person,
    }
    new_parties = models.Parties(**record_to_be_added)
    db.add(new_parties)
    db.commit()
    db.refresh(new_parties)
    parties_inserted_record = new_parties.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parties_inserted_record": parties_inserted_record},
    }
    return res


async def put_parties_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPartiesId,
):
    id: str = raw_data.id
    party_name: str = raw_data.party_name
    party_code: str = raw_data.party_code
    contact_person: str = raw_data.contact_person
    contact_phone: str = raw_data.contact_phone
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Parties)
    query = query.filter(and_(models.Parties.id == id))
    parties_edited_record = query.first()

    if parties_edited_record:
        for key, value in {
            "id": id,
            "party_code": party_code,
            "party_name": party_name,
            "contact_phone": contact_phone,
            "created_at_dt": created_at_dt,
            "contact_person": contact_person,
        }.items():
            setattr(parties_edited_record, key, value)

        db.commit()

        db.refresh(parties_edited_record)

        parties_edited_record = (
            parties_edited_record.to_dict()
            if hasattr(parties_edited_record, "to_dict")
            else vars(parties_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parties_edited_record": parties_edited_record},
    }
    return res


async def delete_parties_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Parties)
    query = query.filter(and_(models.Parties.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        parties_deleted = record_to_delete.to_dict()
    else:
        parties_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"parties_deleted": parties_deleted},
    }
    return res


async def get_trip_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.TripEntries)

    trip_entries_all = query.all()
    trip_entries_all = (
        [new_data.to_dict() for new_data in trip_entries_all]
        if trip_entries_all
        else trip_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_entries_all": trip_entries_all},
    }
    return res


async def get_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    vehicles_one = query.first()

    vehicles_one = (
        (
            vehicles_one.to_dict()
            if hasattr(vehicles_one, "to_dict")
            else vars(vehicles_one)
        )
        if vehicles_one
        else vehicles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_one": vehicles_one},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def put_diesel_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDieselEntriesId,
):
    id: str = raw_data.id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    entry_date: str = convert_to_datetime(raw_data.entry_date)
    liters_filled: float = raw_data.liters_filled
    rate_per_liter: float = raw_data.rate_per_liter
    total_amount: float = raw_data.total_amount
    pump_station: str = raw_data.pump_station
    remarks: str = raw_data.remarks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DieselEntries)
    query = query.filter(and_(models.DieselEntries.id == id))
    diesel_entries_edited_record = query.first()

    if diesel_entries_edited_record:
        for key, value in {
            "id": id,
            "remarks": remarks,
            "entry_date": entry_date,
            "vehicle_id": vehicle_id,
            "pump_station": pump_station,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "liters_filled": liters_filled,
            "rate_per_liter": rate_per_liter,
        }.items():
            setattr(diesel_entries_edited_record, key, value)

        db.commit()

        db.refresh(diesel_entries_edited_record)

        diesel_entries_edited_record = (
            diesel_entries_edited_record.to_dict()
            if hasattr(diesel_entries_edited_record, "to_dict")
            else vars(diesel_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diesel_entries_edited_record": diesel_entries_edited_record},
    }
    return res


async def delete_diesel_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DieselEntries)
    query = query.filter(and_(models.DieselEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        diesel_entries_deleted = record_to_delete.to_dict()
    else:
        diesel_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diesel_entries_deleted": diesel_entries_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """EYDctMTMEEpn3FLd7yyuFF1Dno3JubQpL2hnbphx3VU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_trip_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripEntries)
    query = query.filter(and_(models.TripEntries.id == id))

    trip_entries_one = query.first()

    trip_entries_one = (
        (
            trip_entries_one.to_dict()
            if hasattr(trip_entries_one, "to_dict")
            else vars(trip_entries_one)
        )
        if trip_entries_one
        else trip_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_entries_one": trip_entries_one},
    }
    return res


async def post_trip_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostTripEntries,
):
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    trip_date: str = convert_to_datetime(raw_data.trip_date)
    driver_name: str = raw_data.driver_name
    route_from: str = raw_data.route_from
    route_to: str = raw_data.route_to
    freight_amount: float = raw_data.freight_amount
    trip_status: str = raw_data.trip_status
    remarks: str = raw_data.remarks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "remarks": remarks,
        "route_to": route_to,
        "trip_date": trip_date,
        "route_from": route_from,
        "vehicle_id": vehicle_id,
        "driver_name": driver_name,
        "trip_status": trip_status,
        "created_at_dt": created_at_dt,
        "freight_amount": freight_amount,
    }
    new_trip_entries = models.TripEntries(**record_to_be_added)
    db.add(new_trip_entries)
    db.commit()
    db.refresh(new_trip_entries)
    trip_entries_inserted_record = new_trip_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_entries_inserted_record": trip_entries_inserted_record},
    }
    return res


async def put_trip_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTripEntriesId,
):
    id: str = raw_data.id
    vehicle_id: Union[int, float] = raw_data.vehicle_id
    trip_date: str = convert_to_datetime(raw_data.trip_date)
    driver_name: str = raw_data.driver_name
    route_from: str = raw_data.route_from
    route_to: str = raw_data.route_to
    freight_amount: float = raw_data.freight_amount
    trip_status: str = raw_data.trip_status
    remarks: str = raw_data.remarks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TripEntries)
    query = query.filter(and_(models.TripEntries.id == id))
    trip_entries_edited_record = query.first()

    if trip_entries_edited_record:
        for key, value in {
            "id": id,
            "remarks": remarks,
            "route_to": route_to,
            "trip_date": trip_date,
            "route_from": route_from,
            "vehicle_id": vehicle_id,
            "driver_name": driver_name,
            "trip_status": trip_status,
            "created_at_dt": created_at_dt,
            "freight_amount": freight_amount,
        }.items():
            setattr(trip_entries_edited_record, key, value)

        db.commit()

        db.refresh(trip_entries_edited_record)

        trip_entries_edited_record = (
            trip_entries_edited_record.to_dict()
            if hasattr(trip_entries_edited_record, "to_dict")
            else vars(trip_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_entries_edited_record": trip_entries_edited_record},
    }
    return res


async def delete_trip_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TripEntries)
    query = query.filter(and_(models.TripEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        trip_entries_deleted = record_to_delete.to_dict()
    else:
        trip_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"trip_entries_deleted": trip_entries_deleted},
    }
    return res


async def post_vehicles(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicles,
):
    party_id: Union[int, float] = raw_data.party_id
    vehicle_number: str = raw_data.vehicle_number
    vehicle_type: str = raw_data.vehicle_type
    driver_name: str = raw_data.driver_name
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "party_id": party_id,
        "is_active": is_active,
        "driver_name": driver_name,
        "vehicle_type": vehicle_type,
        "created_at_dt": created_at_dt,
        "vehicle_number": vehicle_number,
    }
    new_vehicles = models.Vehicles(**record_to_be_added)
    db.add(new_vehicles)
    db.commit()
    db.refresh(new_vehicles)
    vehicles_inserted_record = new_vehicles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_inserted_record": vehicles_inserted_record},
    }
    return res


async def put_vehicles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehiclesId,
):
    id: str = raw_data.id
    party_id: Union[int, float] = raw_data.party_id
    vehicle_number: str = raw_data.vehicle_number
    vehicle_type: str = raw_data.vehicle_type
    driver_name: str = raw_data.driver_name
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))
    vehicles_edited_record = query.first()

    if vehicles_edited_record:
        for key, value in {
            "id": id,
            "party_id": party_id,
            "is_active": is_active,
            "driver_name": driver_name,
            "vehicle_type": vehicle_type,
            "created_at_dt": created_at_dt,
            "vehicle_number": vehicle_number,
        }.items():
            setattr(vehicles_edited_record, key, value)

        db.commit()

        db.refresh(vehicles_edited_record)

        vehicles_edited_record = (
            vehicles_edited_record.to_dict()
            if hasattr(vehicles_edited_record, "to_dict")
            else vars(vehicles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_edited_record": vehicles_edited_record},
    }
    return res


async def delete_vehicles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vehicles)
    query = query.filter(and_(models.Vehicles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicles_deleted = record_to_delete.to_dict()
    else:
        vehicles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicles_deleted": vehicles_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """EYDctMTMEEpn3FLd7yyuFF1Dno3JubQpL2hnbphx3VU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
