# # from fastapi import FastAPI, UploadFile, File
# # import os
# # import uuid
# # import soundfile as sf

# # from audio.preprocessing import process_file
# # from audio.speech_to_text import transcribe_audio

# # from text.clean_text import preprocess_text
# # # from text.sentiment import get_sentiment
# # from text.depression_predictor import predict_all

# # app = FastAPI()

# # UPLOAD_DIR = "uploads"
# # OUTPUT_DIR = "outputs"

# # os.makedirs(UPLOAD_DIR, exist_ok=True)
# # os.makedirs(OUTPUT_DIR, exist_ok=True)

# # SR = 16000

# # @app.get("/")
# # def home():

# #     return {
# #         "message": "Multimodal Depression API Running"
# #     }

# # @app.post("/predict")
# # async def predict(
# #     file: UploadFile = File(...)
# # ):

# #     uid = str(uuid.uuid4())

# #     input_path = os.path.join(
# #         UPLOAD_DIR,
# #         f"{uid}.wav"
# #     )

# #     cleaned_path = os.path.join(
# #         OUTPUT_DIR,
# #         f"{uid}_clean.wav"
# #     )

# #     with open(input_path, "wb") as f:

# #         f.write(await file.read())

# #     cleaned_audio = process_file(input_path)

# #     sf.write(
# #         cleaned_path,
# #         cleaned_audio,
# #         SR
# #     )

# #     transcript = transcribe_audio(
# #         cleaned_path
# #     )

# #     cleaned_text = preprocess_text(
# #         transcript
# #     )

# #     prediction = predict_all(
# #     cleaned_text
# # )

# #     # return {
# #     #     "transcript": transcript,
# #     #     "cleaned_text": cleaned_text,
# #     #     "sentiment": sentiment,
# #     #     "prediction": prediction
# #     # }

# #     return {

# #     "transcript": transcript,

# #     "cleaned_text": cleaned_text,

# #     "sentiment": prediction["sentiment"],

# #     "prediction": prediction["depression"]

# # }

# from fastapi import FastAPI, UploadFile, File
# import os
# import uuid
# import soundfile as sf
# from audio.audio_inference import predict_audio
# from audio.preprocessing import process_file
# from audio.speech_to_text import transcribe_audio

# from text.clean_text import preprocess_text
# # from text.sentiment import get_sentiment
# from text.depression_predictor import predict_all
# from fusion.fusion_inference import predict_fusion
# from audio.audio_inference import load_audio
# from fastapi.middleware.cors import CORSMiddleware

# app = FastAPI()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# UPLOAD_DIR = "uploads"
# OUTPUT_DIR = "outputs"

# os.makedirs(UPLOAD_DIR, exist_ok=True)
# os.makedirs(OUTPUT_DIR, exist_ok=True)

# SR = 16000

# @app.get("/")
# def home():

#     return {
#         "message": "Multimodal Depression API Running"
#     }

# @app.post("/predict-text")
# async def predict(
#     file: UploadFile = File(...)
# ):

#     uid = str(uuid.uuid4())

#     input_path = os.path.join(
#         UPLOAD_DIR,
#         f"{uid}.wav"
#     )

#     cleaned_path = os.path.join(
#         OUTPUT_DIR,
#         f"{uid}_clean.wav"
#     )

#     with open(input_path, "wb") as f:

#         f.write(await file.read())

#     cleaned_audio = process_file(input_path)

#     sf.write(
#         cleaned_path,
#         cleaned_audio,
#         SR
#     )

#     transcript = transcribe_audio(
#         cleaned_path
#     )

#     cleaned_text = preprocess_text(
#         transcript
#     )

#     prediction = predict_all(
#     cleaned_text
# )

#     # return {
#     #     "transcript": transcript,
#     #     "cleaned_text": cleaned_text,
#     #     "sentiment": sentiment,
#     #     "prediction": prediction
#     # }

#     return {

#     "transcript": transcript,

#     "cleaned_text": cleaned_text,

#     "sentiment": prediction["sentiment"],

#     "prediction": prediction["depression"]

# }
# @app.post("/predict-audio")
# async def predict_audio_route(
#     file: UploadFile = File(...)
# ):

#     uid = str(uuid.uuid4())

#     input_path = os.path.join(
#         UPLOAD_DIR,
#         f"{uid}.wav"
#     )

#     cleaned_path = os.path.join(
#         OUTPUT_DIR,
#         f"{uid}_clean.wav"
#     )

#     try:

#         # ====================================================
#         # SAVE INPUT
#         # ====================================================

#         with open(input_path, "wb") as f:

#             f.write(await file.read())

#         # ====================================================
#         # PREPROCESS AUDIO
#         # ====================================================

#         cleaned_audio = process_file(
#             input_path
#         )

#         # ====================================================
#         # SAFETY CHECK
#         # ====================================================

#         if cleaned_audio is None:

#             return {
#                 "error": "Audio preprocessing failed"
#             }

#         if len(cleaned_audio) == 0:

#             return {
#                 "error": "Empty processed audio"
#             }

#         # ====================================================
#         # SAVE CLEANED AUDIO
#         # ====================================================

#         sf.write(
#             cleaned_path,
#             cleaned_audio,
#             SR
#         )

#         # ====================================================
#         # PREDICT
#         # ====================================================

#         result = predict_audio(
#             cleaned_path
#         )

#         # ====================================================
#         # OPTIONAL DEBUG INFO
#         # ====================================================

#         result["processed_audio_path"] = cleaned_path

#         return result

#     except Exception as e:

#         return {
#             "error": str(e)
#         }

#     finally:

#         # ====================================================
#         # CLEANUP TEMP FILES
#         # ====================================================

#         try:

#             if os.path.exists(input_path):
#                 os.remove(input_path)

#             if os.path.exists(cleaned_path):
#                 os.remove(cleaned_path)

#         except Exception:
#             pass



# @app.post("/predict-fusion")
# async def predict_fusion_api(
#     file: UploadFile = File(...)
# ):

#     uid = str(uuid.uuid4())

#     input_path = os.path.join(
#         UPLOAD_DIR,
#         f"{uid}.wav"
#     )

#     cleaned_path = os.path.join(
#         OUTPUT_DIR,
#         f"{uid}_clean.wav"
#     )

#     with open(input_path, "wb") as f:

#         f.write(await file.read())

#     # =========================
#     # CLEAN AUDIO
#     # =========================

#     cleaned_audio = process_file(input_path)

#     sf.write(
#         cleaned_path,
#         cleaned_audio,
#         SR
#     )

#     # =========================
#     # SPEECH TO TEXT
#     # =========================

#     transcript = transcribe_audio(
#         cleaned_path
#     )

#     cleaned_text = preprocess_text(
#         transcript
#     )

#     # =========================
#     # AUDIO TENSOR
#     # =========================

#     audio_tensor, audio_mask = load_audio(
#         cleaned_path
#     )

#     # =========================
#     # FUSION PREDICTION
#     # =========================

#     prediction = predict_fusion(
#         cleaned_text,
#         audio_tensor,
#         audio_mask
#     )

#     # =========================
# # TEXT SENTIMENT
# # =========================

#     text_result = predict_all(
#         cleaned_text
#     )

#     return {

#         "transcript": transcript,

#         "cleaned_text": cleaned_text,

#         "fusion_prediction": prediction,

#         "sentiment": text_result["sentiment"]
#     }
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

import os
import uuid
import soundfile as sf

from datetime import datetime

# ============================================================
# DATABASE/routes
# ============================================================

from database import db
from routes.auth_routes import (
    router as auth_router
)

# ============================================================
# AUDIO
# ============================================================

from audio.audio_inference import (
    predict_audio,
    load_audio
)

from audio.preprocessing import process_file
from audio.speech_to_text import transcribe_audio

# ============================================================
# TEXT
# ============================================================

from text.clean_text import preprocess_text
from text.depression_predictor import predict_all

# ============================================================
# FUSION
# ============================================================

from fusion.fusion_inference import predict_fusion

# ============================================================
# FASTAPI
# ============================================================

app = FastAPI()
app.include_router(auth_router)

# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# PATHS
# ============================================================

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

SR = 16000

# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return {
        "message": "Multimodal Depression API Running"
    }

# ============================================================
# TEXT PREDICTION API
# ============================================================

@app.post("/predict-text")
async def predict_text(
    file: UploadFile = File(...)
):

    uid = str(uuid.uuid4())

    input_path = os.path.join(
        UPLOAD_DIR,
        f"{uid}.wav"
    )

    cleaned_path = os.path.join(
        OUTPUT_DIR,
        f"{uid}_clean.wav"
    )

    try:

        # ====================================================
        # SAVE INPUT
        # ====================================================

        with open(input_path, "wb") as f:
            f.write(await file.read())

        # ====================================================
        # CLEAN AUDIO
        # ====================================================

        cleaned_audio = process_file(
            input_path
        )

        sf.write(
            cleaned_path,
            cleaned_audio,
            SR
        )

        # ====================================================
        # TRANSCRIBE
        # ====================================================

        transcript = transcribe_audio(
            cleaned_path
        )

        cleaned_text = preprocess_text(
            transcript
        )

        # ====================================================
        # TEXT MODEL
        # ====================================================

        prediction = predict_all(
            cleaned_text
        )

        return {

            "transcript": transcript,

            "cleaned_text": cleaned_text,

            "sentiment": prediction["sentiment"],

            "prediction": prediction["depression"]
        }

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        # ====================================================
        # CLEANUP
        # ====================================================

        try:

            if os.path.exists(input_path):
                os.remove(input_path)

            if os.path.exists(cleaned_path):
                os.remove(cleaned_path)

        except Exception:
            pass

# ============================================================
# AUDIO ONLY API
# ============================================================

@app.post("/predict-audio")
async def predict_audio_route(
    file: UploadFile = File(...)
):

    uid = str(uuid.uuid4())

    input_path = os.path.join(
        UPLOAD_DIR,
        f"{uid}.wav"
    )

    cleaned_path = os.path.join(
        OUTPUT_DIR,
        f"{uid}_clean.wav"
    )

    try:

        # ====================================================
        # SAVE INPUT
        # ====================================================

        with open(input_path, "wb") as f:
            f.write(await file.read())

        # ====================================================
        # PREPROCESS
        # ====================================================

        cleaned_audio = process_file(
            input_path
        )

        if cleaned_audio is None:

            return {
                "error": "Audio preprocessing failed"
            }

        if len(cleaned_audio) == 0:

            return {
                "error": "Empty processed audio"
            }

        # ====================================================
        # SAVE CLEANED AUDIO
        # ====================================================

        sf.write(
            cleaned_path,
            cleaned_audio,
            SR
        )

        # ====================================================
        # PREDICT
        # ====================================================

        result = predict_audio(
            cleaned_path
        )

        result["processed_audio_path"] = cleaned_path

        return result

    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        # ====================================================
        # CLEANUP
        # ====================================================

        try:

            if os.path.exists(input_path):
                os.remove(input_path)

            if os.path.exists(cleaned_path):
                os.remove(cleaned_path)

        except Exception:
            pass

# ============================================================
# FUSION API
# ============================================================

@app.post("/predict-fusion")
async def predict_fusion_api(
    file: UploadFile = File(...)
):

    uid = str(uuid.uuid4())

    input_path = os.path.join(
        UPLOAD_DIR,
        f"{uid}.wav"
    )

    cleaned_path = os.path.join(
        OUTPUT_DIR,
        f"{uid}_clean.wav"
    )

    try:

        # ====================================================
        # SAVE INPUT FILE
        # ====================================================

        with open(input_path, "wb") as f:
            f.write(await file.read())

        # ====================================================
        # CLEAN AUDIO
        # ====================================================

        cleaned_audio = process_file(
            input_path
        )

        if cleaned_audio is None:

            return {
                "error": "Audio preprocessing failed"
            }

        sf.write(
            cleaned_path,
            cleaned_audio,
            SR
        )

        # ====================================================
        # SPEECH TO TEXT
        # ====================================================

        transcript = transcribe_audio(
            cleaned_path
        )

        cleaned_text = preprocess_text(
            transcript
        )

        # ====================================================
        # LOAD AUDIO TENSOR
        # ====================================================

        audio_tensor, audio_mask = load_audio(
            cleaned_path
        )

        # ====================================================
        # FUSION PREDICTION
        # ====================================================

        prediction = predict_fusion(
            cleaned_text,
            audio_tensor,
            audio_mask
        )

        # ====================================================
        # TEXT SENTIMENT
        # ====================================================

        text_result = predict_all(
            cleaned_text
        )

        # ====================================================
        # DATABASE SAVE
        # ====================================================

        analysis_collection = db.analysis_sessions

        session_data = {

            "session_id": uid,

            "transcript": transcript,

            "cleaned_text": cleaned_text,

            "fusion_prediction": prediction,

            "sentiment": text_result["sentiment"],

            "audio_file": cleaned_path,

            "created_at": datetime.utcnow()
        }

        inserted = await analysis_collection.insert_one(
            session_data
        )

        # ====================================================
        # RESPONSE
        # ====================================================
        response_data = {

            "db_id": str(inserted.inserted_id),

            "session_id": uid,

            "transcript": transcript,

            "cleaned_text": cleaned_text,

            "fusion_prediction": prediction,

            "sentiment": text_result["sentiment"]
        }

        print("\n========== FINAL API RESPONSE ==========")

        print(response_data)

        return response_data
       


    except Exception as e:

        return {
            "error": str(e)
        }

    finally:

        # ====================================================
        # CLEANUP TEMP FILES
        # ====================================================

        try:

            if os.path.exists(input_path):
                os.remove(input_path)

            if os.path.exists(cleaned_path):
                os.remove(cleaned_path)

        except Exception:
            pass


# ============================================================
# TREND API
# ============================================================

@app.get("/sessions/trend")
async def get_trend_data():

    try:

        analysis_collection = db.analysis_sessions

        sessions = await (
            analysis_collection
            .find()
            .sort("created_at", 1)
            .to_list(length=100)
        )

        trend = []

        for s in sessions:

            probs = s.get(
                "fusion_prediction",
                {}
            ).get(
                "probabilities",
                {}
            )

            score = (
                probs.get(
                    "non_depressed",
                    0
                ) * 100
            )

            created = s.get(
                "created_at"
            )

            day = created.strftime(
                "%a"
            )

            trend.append({

                "day": day,

                "score": round(
                    score,
                    1
                )
            })

        print("\n========== TREND DATA ==========")

        print(trend)

        return trend

    except Exception as e:

        print("\n========== TREND ERROR ==========")

        print(str(e))

        return {
            "error": str(e)
        }