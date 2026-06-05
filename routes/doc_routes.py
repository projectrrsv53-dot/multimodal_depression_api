# ============================================================
# GET VERIFIED DOCTORS API
# ============================================================

from fastapi import APIRouter
from database import db

router = APIRouter()


@router.get("/doctors")
async def get_doctors():

    doctors = []

    cursor = db.users.find({

        "role": "doctor",

        "is_verified": True,

        "is_active": True
    })

    async for user in cursor:

        doctor_profile = await db.doctor_profiles.find_one({

            "user_id":
                user["user_id"]
        })

        doctors.append({

            "user_id":
                user["user_id"],

            "name":
                user["name"],

            "email":
                user["email"],

            "specialization":

                doctor_profile.get(
                    "specialization",
                    ""
                ) if doctor_profile else "",

            "hospital_name":

                doctor_profile.get(
                    "hospital_name",
                    ""
                ) if doctor_profile else "",

            "years_experience":

                doctor_profile.get(
                    "years_experience",
                    0
                ) if doctor_profile else 0
        })

    return {

        "doctors":
            doctors
    }
@router.post("/doctor/note")
async def add_doctor_note(data: dict):

    note = {

        "session_id":
            data.get("session_id"),

        "patient_id":
            data.get("patient_id"),

        "doctor_id":
            data.get("doctor_id"),

        "doctor_name":
            data.get("doctor_name"),

        "note":
            data.get("note"),

        "private_note":
            True,

        "created_at":
            datetime.utcnow(),

        "updated_at":
            None
    }

    result = await db.doctor_notes.insert_one(note)

    return {

        "message":
            "Note added successfully",

        "note_id":
            str(result.inserted_id)
    }
@router.get("/doctor/notes/{session_id}")
async def get_notes(session_id: str):

    notes = []

    cursor = db.doctor_notes.find({

        "session_id": session_id
    })

    async for note in cursor:

        notes.append({

            "id":
                str(note["_id"]),

            "doctor_name":
                note["doctor_name"],

            "note":
                note["note"],

            "created_at":
                str(note["created_at"])
        })

    return {

        "notes": notes
    }