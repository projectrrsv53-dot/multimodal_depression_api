from fastapi import APIRouter
from pymongo import ReturnDocument
from database import db
from pydantic import BaseModel

from passwordhashing import (
    hash_password,
    verify_password
)

import random

router = APIRouter()


# ============================================================
# REGISTER API
# ============================================================
# ============================================================
# REQUEST MODEL
# ============================================================

# ============================================================
# REGISTER REQUEST MODEL
# ============================================================

class RegisterRequest(BaseModel):

    # ========================================================
    # BASIC INFO
    # ========================================================

    name: str

    email: str

    phone: str

    age: int

    gender: str

    # ========================================================
    # SECURITY
    # ========================================================

    password: str

    role: str

    # ========================================================
    # EMERGENCY CONTACT
    # ========================================================

    emergency_contact_name:str | None = None

    emergency_contact_phone:str | None = None

    emergency_contact_relation:str | None = None

    # ========================================================
    # OPTIONAL
    # ========================================================

    preferred_doctor_id:str | None = None

    primary_concern:str | None = None

    # ========================================================
    # CONSENT
    # ========================================================

    consent_given: bool = False


 #============================================================
# AUTO INCREMENT FUNCTION
# ============================================================

async def get_next_sequence(name: str):

    counter = await db.counters.find_one_and_update(

        {"_id": name},

        {"$inc": {"sequence_value": 1}},

        return_document=ReturnDocument.AFTER
    )

    return counter["sequence_value"]
# @router.post("/register")
# async def register_user(data: RegisterRequest):

#     users = db.users

#     # ========================================================
#     # CHECK EXISTING EMAIL
#     # ========================================================

#     existing = await users.find_one({
#         "email": data.email
#     })

#     if existing:

#         return {
#             "error": "Email already exists"
#         }

#     role = data.role

#     # ========================================================
#     # GENERATE USER ID
#     # ========================================================

#     if role == "patient":

#         seq = await get_next_sequence(
#             "patient_id"
#         )

#         user_id = f"PAT_{seq:04d}"

#     elif role == "doctor":

#         seq = await get_next_sequence(
#             "doctor_id"
#         )

#         user_id = f"DOC_{seq:04d}"

#     elif role == "admin":

#         seq = await get_next_sequence(
#             "admin_id"
#         )

#         user_id = f"ADM_{seq:04d}"

#     else:

#         return {
#             "error": "Invalid role"
#         }

#     # ========================================================
#     # HASH PASSWORD
#     # ========================================================

#     hashed = hash_password(
#         data.password
#     )

#     # ========================================================
#     # USER OBJECT
#     # ========================================================

#     user = {

#         "user_id": user_id,

#         "name": data.name,

#         "email": data.email,

#         "password_hash": hashed,

#         "role": role
#     }

#     result = await users.insert_one(user)

#     return {

#         "message": "User created successfully",

#         "user_id": user_id,

#         "mongo_id": str(result.inserted_id)
#     }
# ============================================================
# REGISTER API
# ============================================================

@router.post("/register")
async def register_user(data: RegisterRequest):

    users = db.users

    # ========================================================
    # CHECK EXISTING EMAIL
    # ========================================================

    existing = await users.find_one({

        "email": data.email
    })

    if existing:

        return {
            "error": "Email already exists"
        }

    role = data.role.lower()

    # ========================================================
    # GENERATE USER ID
    # ========================================================

    if role == "patient":

        seq = await get_next_sequence(
            "patient_id"
        )

        user_id = f"PAT_{seq:04d}"

    elif role == "doctor":

        seq = await get_next_sequence(
            "doctor_id"
        )

        user_id = f"DOC_{seq:04d}"

    elif role == "admin":

        seq = await get_next_sequence(
            "admin_id"
        )

        user_id = f"ADM_{seq:04d}"

    else:

        return {
            "error": "Invalid role"
        }

    # ========================================================
    # HASH PASSWORD
    # ========================================================

    hashed = hash_password(
        data.password
    )

    # ========================================================
    # USER OBJECT
    # ========================================================

    user = {

        # ====================================================
        # SYSTEM INFO
        # ====================================================

        "user_id": user_id,

        "role": role,

        # ====================================================
        # BASIC INFO
        # ====================================================

        "name": data.name,

        "email": data.email,

        "phone": data.phone,

        "age": data.age,

        "gender": data.gender,

        # ====================================================
        # SECURITY
        # ====================================================

        "password_hash": hashed,

        # ====================================================
        # EMERGENCY CONTACT
        # ====================================================

        "emergency_contact": {

            "name":
                data.emergency_contact_name,

            "phone":
                data.emergency_contact_phone,

            "relation":
                data.emergency_contact_relation
        },

        # ====================================================
        # OPTIONAL
        # ====================================================

        "preferred_doctor_id":
            data.preferred_doctor_id,

        "primary_concern":
            data.primary_concern,

        # ====================================================
        # CONSENT
        # ====================================================

        "consent_given":
            data.consent_given
    }

    # ========================================================
    # SAVE USER
    # ========================================================

    result = await users.insert_one(user)

    # ========================================================
    # RESPONSE
    # ========================================================

    return {

        "message":
            "User created successfully",

        "user_id": user_id,

        "mongo_id":
            str(result.inserted_id)
    }
# # ============================================================
# # LOGIN API
# # ============================================================

# @router.post("/login")
# async def login_user(data: dict):

#     users = db.users

#     identifier = data["identifier"]

#     # ========================================================
#     # FIND USER
#     # ========================================================

#     user = await users.find_one({

#         "$or": [

#             {"email": identifier},

#             {"user_id": identifier}
#         ]
#     })

#     if not user:

#         return {
#             "error": "User not found"
#         }

#     # ========================================================
#     # VERIFY PASSWORD
#     # ========================================================

#     valid = verify_password(
#         data["password"],
#         user["password_hash"]
#     )

#     if not valid:

#         return {
#             "error": "Invalid password"
#         }

#     # ========================================================
#     # SUCCESS
#     # ========================================================

#     return {

#         "message": "Login successful",

#         "user": {

#             "id": str(user["_id"]),

#             "user_id": user["user_id"],

#             "name": user["name"],

#             "email": user["email"],

#             "role": user["role"]
#         }
#     }
# ============================================================
# LOGIN REQUEST MODEL
# ============================================================

class LoginRequest(BaseModel):

    identifier: str

    password: str

    role: str

# ============================================================
# LOGIN API
# ============================================================

@router.post("/login")
async def login_user(data: LoginRequest):

    users = db.users

    identifier = data.identifier

    role = data.role.lower()

    # ========================================================
    # FIND USER
    # ========================================================

    user = await users.find_one({

        "$or": [

            {"email": identifier},

            {"user_id": identifier}
        ]
    })

    if not user:

        return {
            "error": "User not found"
        }

    # ========================================================
    # ROLE CHECK
    # ========================================================

    if user["role"].lower() != role.lower():

        return {
            "error": "Invalid role login"
        }

    # ========================================================
    # VERIFY PASSWORD
    # ========================================================

    valid = verify_password(
        data.password,
        user["password_hash"]
    )

    if not valid:

        return {
            "error": "Invalid password"
        }

    # ========================================================
    # SUCCESS
    # ========================================================

    return {

        "message": "Login successful",

        "user": {

            "id": str(user["_id"]),

            "user_id": user["user_id"],

            "name": user["name"],

            "email": user["email"],

            "role": user["role"]
        }
    }


