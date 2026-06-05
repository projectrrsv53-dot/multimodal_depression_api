
from fastapi import APIRouter
from database import db
from datetime import datetime

from email_services import (

    send_verification_email,

    send_rejection_email
)

router = APIRouter()

# ============================================================
# ADMIN VERIFY DOCTOR
# ============================================================

@router.patch("/admin/verify-doctor/{user_id}")
async def verify_doctor(user_id: str):

    user = await db.users.find_one({

        "user_id": user_id,

        "role": "doctor"
    })

    if not user:

        return {
            "error": "Doctor not found"
        }

    # ========================================================
    # ALREADY VERIFIED
    # ========================================================

    if user.get(

        "verification_status"

    ) == "approved":

        return {

            "error":
                "Doctor already verified"
        }

    # ========================================================
    # UPDATE USER
    # ========================================================

    await db.users.update_one(

        {"user_id": user_id},

        {
            "$set": {

                "verification_status":
                    "approved",

                "is_active":
                    True
            }
        }
    )

    # ========================================================
    # UPDATE PROFILE
    # ========================================================

    await db.doctor_profiles.update_one(

        {"user_id": user_id},

        {
            "$set": {

                "verification_status":
                    "approved",

                "verified_at":
                    datetime.utcnow()
            }
        }
    )

    # ========================================================
    # SEND EMAIL
    # ========================================================

    await send_verification_email(

        user["email"],

        user["name"]
    )

    return {

        "message":
            "Doctor verified successfully"
    }


# ============================================================
# ADMIN REJECT DOCTOR
# ============================================================

@router.patch("/admin/reject-doctor/{user_id}")
async def reject_doctor(user_id: str):

    user = await db.users.find_one({

        "user_id": user_id,

        "role": "doctor"
    })

    if not user:

        return {
            "error": "Doctor not found"
        }

    # ========================================================
    # UPDATE USER
    # ========================================================

    await db.users.update_one(

        {"user_id": user_id},

        {
            "$set": {

                "verification_status":
                    "rejected",

                "is_active":
                    False
            }
        }
    )

    # ========================================================
    # UPDATE PROFILE
    # ========================================================

    await db.doctor_profiles.update_one(

        {"user_id": user_id},

        {
            "$set": {

                "verification_status":
                    "rejected",

                "verified_at":
                    datetime.utcnow()
            }
        }
    )

    # ========================================================
    # SEND EMAIL
    # ========================================================

    await send_rejection_email(

        user["email"],

        user["name"]
    )

    return {

        "message":
            "Doctor rejected successfully"
    }


# ============================================================
# GET PENDING DOCTOR REQUESTS
# ============================================================

@router.get("/admin/pending-doctors")
async def get_pending_doctors():

    doctors = []

    cursor = db.doctor_profiles.find({

        "verification_status":
            "pending"
    })

    async for doc in cursor:

        user = await db.users.find_one({

            "user_id":
                doc["user_id"]
        })

        if not user:
            continue

        doctors.append({

            "user_id":
                doc["user_id"],

            "name":
                user.get("name"),

            "email":
                user.get("email"),

            "phone":
                user.get("phone"),

            "specialization":
                doc.get("specialization"),

            "license_id":
                doc.get("license_id"),

            "hospital_name":
                doc.get("hospital_name"),

            "years_experience":
                doc.get("years_experience"),

            "verification_status":
                doc.get("verification_status"),

            "created_at":
                str(doc.get("created_at"))
        })

    return {

        "pending_doctors":
            doctors
    }


# ============================================================
# GET APPROVED DOCTORS
# ============================================================

@router.get("/admin/approved-doctors")
async def get_approved_doctors():

    doctors = []

    cursor = db.doctor_profiles.find({

        "verification_status":
            "approved"
    })

    async for doc in cursor:

        user = await db.users.find_one({

            "user_id":
                doc["user_id"]
        })

        if not user:
            continue

        doctors.append({

            "user_id":
                doc["user_id"],

            "name":
                user.get("name"),

            "email":
                user.get("email"),

            "phone":
                user.get("phone"),

            "specialization":
                doc.get("specialization"),

            "hospital_name":
                doc.get("hospital_name"),

            "years_experience":
                doc.get("years_experience"),

            "verification_status":
                doc.get("verification_status")
        })

    return {

        "approved_doctors":
            doctors
    }


# ============================================================
# GET REJECTED DOCTORS
# ============================================================

@router.get("/admin/rejected-doctors")
async def get_rejected_doctors():

    doctors = []

    cursor = db.doctor_profiles.find({

        "verification_status":
            "rejected"
    })

    async for doc in cursor:

        user = await db.users.find_one({

            "user_id":
                doc["user_id"]
        })

        if not user:
            continue

        doctors.append({

            "user_id":
                doc["user_id"],

            "name":
                user.get("name"),

            "email":
                user.get("email"),

            "phone":
                user.get("phone"),

            "specialization":
                doc.get("specialization"),

            "hospital_name":
                doc.get("hospital_name"),

            "years_experience":
                doc.get("years_experience"),

            "verification_status":
                doc.get("verification_status")
        })

    return {

        "rejected_doctors":
            doctors
    }
# ============================================================
# GET ALL PATIENTS
# ============================================================

@router.get("/admin/patients")
async def get_patients():

    patients = []

    cursor = db.patient_profiles.find()

    async for profile in cursor:

        user = await db.users.find_one({
            "user_id": profile["user_id"]
        })

        if not user:
            continue

        patients.append({

            "user_id":
                profile["user_id"],

            "name":
                user.get("name"),

            "email":
                user.get("email"),

            "phone":
                user.get("phone"),

            "age":
                profile.get("age"),

            "gender":
                profile.get("gender"),

            "created_at":
                str(profile.get("created_at"))
        })

    return {
        "patients": patients
    }
