import torch
import torch.nn as nn
import torch.nn.functional as F

from transformers import (
    BertTokenizerFast,
    BertModel,
    AutoModel
)

# ============================================================
# CONFIG
# ============================================================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

TEXT_MODEL_PATH = "models/bert-base-uncased"
WAVLM_PATH = "models/wavlm-base"

FUSION_MODEL_PATH = "models/redesign_fusion_model.pt"

TEXT_PROJ_DIM = 128
AUDIO_PROJ_DIM = 128
FUSION_DIM = 256

MAX_LEN = 160

# ============================================================
# TOKENIZER
# ============================================================

tokenizer = BertTokenizerFast.from_pretrained(
    TEXT_MODEL_PATH,
    local_files_only=True
)

# ============================================================
# TEXT ENCODER
# ============================================================

class TextEncoder(nn.Module):

    def __init__(self):

        super().__init__()

        self.bert = BertModel.from_pretrained(
            TEXT_MODEL_PATH,
            local_files_only=True
        )

        hidden = self.bert.config.hidden_size

        self.proj = nn.Sequential(
            nn.Linear(hidden * 2, TEXT_PROJ_DIM),
            nn.LayerNorm(TEXT_PROJ_DIM),
            nn.GELU(),
        )

    def encode(
        self,
        ids,
        mask
    ):

        out = self.bert(
            ids,
            attention_mask=mask
        )

        cls_pooled = out.last_hidden_state[:, 0]

        token_mask = mask.unsqueeze(-1).float()

        mean_pooled = (
            out.last_hidden_state * token_mask
        ).sum(dim=1)

        mean_pooled = mean_pooled / token_mask.sum(
            dim=1
        ).clamp(min=1e-6)

        combined = torch.cat(
            [cls_pooled, mean_pooled],
            dim=1
        )

        emb = self.proj(combined)

        return emb

# ============================================================
# ATTENTION POOL
# ============================================================

class AttentionPool(nn.Module):

    def __init__(self, dim):

        super().__init__()

        self.scorer = nn.Sequential(
            nn.LayerNorm(dim),
            nn.Linear(dim, dim // 2),
            nn.Tanh(),
            nn.Dropout(0.1),
            nn.Linear(dim // 2, 1),
        )

    def forward(
        self,
        x,
        mask=None
    ):

        scores = self.scorer(x).squeeze(-1)

        if mask is not None:

            scores = scores.masked_fill(
                ~mask.bool(),
                torch.finfo(scores.dtype).min
            )

        weights = torch.softmax(
            scores,
            dim=-1
        )

        pooled = (
            x * weights.unsqueeze(-1)
        ).sum(dim=1)

        return pooled

# ============================================================
# AUDIO ENCODER
# ============================================================

class AudioEncoder(nn.Module):

    def __init__(self):

        super().__init__()

        self.encoder = AutoModel.from_pretrained(
            WAVLM_PATH,
            local_files_only=True
        )

        hidden = self.encoder.config.hidden_size

        self.pool = AttentionPool(hidden)

        self.proj = nn.Sequential(
            nn.Linear(hidden, AUDIO_PROJ_DIM),
            nn.LayerNorm(AUDIO_PROJ_DIM),
            nn.GELU(),
        )

    def encode(
        self,
        audio,
        audio_mask
    ):

        hidden = self.encoder(
            audio,
            attention_mask=audio_mask
        ).last_hidden_state

        pooled = self.pool(hidden)

        emb = self.proj(pooled)

        return emb

# ============================================================
# FUSION MODEL
# ============================================================

class FusionModel(nn.Module):

    def __init__(self):

        super().__init__()

        self.gate = nn.Linear(
            TEXT_PROJ_DIM + AUDIO_PROJ_DIM,
            TEXT_PROJ_DIM + AUDIO_PROJ_DIM
        )

        self.pre_residual = nn.Linear(
            TEXT_PROJ_DIM + AUDIO_PROJ_DIM + TEXT_PROJ_DIM,
            FUSION_DIM
        )

        self.mlp = nn.Sequential(
            nn.LayerNorm(FUSION_DIM),
            nn.GELU(),
            nn.Dropout(0.3),

            nn.Linear(FUSION_DIM, FUSION_DIM),

            nn.LayerNorm(FUSION_DIM),
            nn.GELU(),
            nn.Dropout(0.2),
        )

        self.classifier = nn.Linear(
            FUSION_DIM,
            2
        )

    def forward(
        self,
        text_emb,
        audio_emb
    ):

        combined = torch.cat(
            [text_emb, audio_emb],
            dim=1
        )

        gate = torch.sigmoid(
            self.gate(combined)
        )

        gate_text = gate[:, :TEXT_PROJ_DIM]
        gate_audio = gate[:, TEXT_PROJ_DIM:]

        interaction = text_emb * audio_emb

        combined = torch.cat([
            gate_text * text_emb,
            gate_audio * audio_emb,
            interaction
        ], dim=1)

        fused = self.pre_residual(combined)

        fused = fused + self.mlp(fused)

        logits = self.classifier(fused)

        return logits

# ============================================================
# LOAD MODELS
# ============================================================

text_model = TextEncoder().to(DEVICE)
audio_model = AudioEncoder().to(DEVICE)
fusion_model = FusionModel().to(DEVICE)

checkpoint = torch.load(
    FUSION_MODEL_PATH,
    map_location=DEVICE
)

fusion_model.load_state_dict(
    checkpoint["model"],
    strict=False
)

fusion_model.eval()
text_model.eval()
audio_model.eval()

# ============================================================
# PREDICT
# ============================================================

def predict_fusion(
    text,
    audio,
    audio_mask
):

    enc = tokenizer(
        text,
        padding="max_length",
        truncation=True,
        max_length=MAX_LEN,
        return_tensors="pt"
    )

    ids = enc["input_ids"].to(DEVICE)
    mask = enc["attention_mask"].to(DEVICE)

    with torch.no_grad():

        text_emb = text_model.encode(
            ids,
            mask
        )

        audio_emb = audio_model.encode(
            audio,
            audio_mask
        )

        logits = fusion_model(
            text_emb,
            audio_emb
        )

        probs = torch.softmax(
            logits,
            dim=-1
        )[0]

        pred = torch.argmax(probs).item()

    label = (
        "Depressed"
        if pred == 1
        else "Non-Depressed"
    )

    return {

        "prediction": label,

        "confidence": float(
            probs[pred]
        ),

        "probabilities": {

            "non_depressed": float(
                probs[0]
            ),

            "depressed": float(
                probs[1]
            )
        }
    }
# import torch
# import torch.nn as nn
# import torch.nn.functional as F
# import numpy as np
# import soundfile as sf
# import whisper

# from transformers import (
#     BertTokenizerFast,
#     BertModel,
#     AutoModel
# )

# from audio.preprocessing import process_file

# # ============================================================
# # DEVICE
# # ============================================================

# DEVICE = torch.device(
#     "cuda" if torch.cuda.is_available() else "cpu"
# )

# # ============================================================
# # PATHS
# # ============================================================

# TEXT_MODEL_PATH = "models/bert-base-uncased"
# WAVLM_PATH = "models/wavlm-base"

# TEXT_ENCODER_PATH = "models/depression_model.pt"
# AUDIO_ENCODER_PATH = "models/audio_only_encoder.pt"
# FUSION_MODEL_PATH = "models/fusion_model_2.pt"

# # ============================================================
# # CONFIG
# # ============================================================

# TEXT_PROJ_DIM = 128
# AUDIO_PROJ_DIM = 128
# FUSION_DIM = 256

# MAX_LEN = 128

# AUDIO_SR = 16000
# MAX_AUDIO_SECONDS = 15
# MAX_AUDIO_SAMPLES = AUDIO_SR * MAX_AUDIO_SECONDS
# MIN_WAVLM_INPUT_SAMPLES = 400

# # ============================================================
# # TOKENIZER
# # ============================================================

# tokenizer = BertTokenizerFast.from_pretrained(
#     TEXT_MODEL_PATH,
#     local_files_only=True
# )

# # ============================================================
# # WHISPER
# # ============================================================

# whisper_model = whisper.load_model("small")

# # ============================================================
# # ATTENTION POOL
# # ============================================================

# class AttentionPool(nn.Module):

#     def __init__(self, dim):

#         super().__init__()

#         self.scorer = nn.Sequential(
#             nn.LayerNorm(dim),
#             nn.Linear(dim, dim // 2),
#             nn.Tanh(),
#             nn.Dropout(0.1),
#             nn.Linear(dim // 2, 1),
#         )

#     def forward(self, x, mask=None):

#         scores = self.scorer(x).squeeze(-1)

#         if mask is not None:

#             scores = scores.masked_fill(
#                 ~mask.bool(),
#                 torch.finfo(scores.dtype).min
#             )

#         weights = torch.softmax(scores, dim=-1)

#         pooled = (
#             x * weights.unsqueeze(-1)
#         ).sum(dim=1)

#         return pooled

# # ============================================================
# # TEXT ENCODER
# # ============================================================

# class TextEncoder(nn.Module):

#     def __init__(self):

#         super().__init__()

#         self.bert = BertModel.from_pretrained(
#             TEXT_MODEL_PATH,
#             local_files_only=True
#         )

#         hidden = self.bert.config.hidden_size

#         self.attention_pool = nn.Sequential(
#             nn.Linear(hidden, 256),
#             nn.Tanh(),
#             nn.Linear(256, 1),
#         )

#         self.proj = nn.Sequential(
#             nn.Dropout(0.2),
#             nn.Linear(hidden * 4, TEXT_PROJ_DIM),
#             nn.LayerNorm(TEXT_PROJ_DIM),
#             nn.GELU(),
#         )

#         # SAME AS TRAINING CODE
#         self.sentiment_head = nn.Sequential(
#             nn.LayerNorm(hidden * 4),
#             nn.Linear(hidden * 4, 128),
#             nn.GELU(),
#             nn.Dropout(0.2),
#             nn.Linear(128, 2),
#         )

#     def forward_features(self, ids, mask):

#         out = self.bert(
#             ids,
#             attention_mask=mask
#         )

#         hidden_states = out.last_hidden_state

#         token_mask = mask.unsqueeze(-1).float()

#         mean_pool = (
#             hidden_states * token_mask
#         ).sum(dim=1)

#         mean_pool = mean_pool / token_mask.sum(
#             dim=1
#         ).clamp(min=1e-6)

#         masked_hidden = hidden_states.masked_fill(
#             token_mask == 0,
#             -1e9
#         )

#         max_pool = masked_hidden.max(dim=1).values

#         attn_scores = self.attention_pool(
#             hidden_states
#         ).squeeze(-1)

#         attn_scores = attn_scores.masked_fill(
#             mask == 0,
#             -1e9
#         )

#         attn_weights = torch.softmax(
#             attn_scores,
#             dim=1
#         )

#         attn_pool = torch.sum(
#             hidden_states * attn_weights.unsqueeze(-1),
#             dim=1
#         )

#         cls = hidden_states[:, 0]

#         combined = torch.cat([
#             cls,
#             mean_pool,
#             max_pool,
#             attn_pool
#         ], dim=1)

#         return combined

#     def encode(self, ids, mask):

#         combined = self.forward_features(
#             ids,
#             mask
#         )

#         emb = self.proj(combined)

#         return emb

#     def predict_sentiment(self, ids, mask):

#         combined = self.forward_features(
#             ids,
#             mask
#         )

#         logits = self.sentiment_head(combined)

#         return logits

# # ============================================================
# # AUDIO ENCODER
# # ============================================================

# class AudioEncoder(nn.Module):

#     def __init__(self):

#         super().__init__()

#         self.encoder = AutoModel.from_pretrained(
#             WAVLM_PATH,
#             local_files_only=True
#         )

#         hidden = self.encoder.config.hidden_size

#         self.pool = AttentionPool(hidden)

#         self.proj = nn.Sequential(
#             nn.Linear(hidden, AUDIO_PROJ_DIM),
#             nn.LayerNorm(AUDIO_PROJ_DIM),
#             nn.GELU(),
#             nn.Dropout(0.2),
#         )

#     def _frame_mask(self, hidden, audio_mask):

#         try:

#             return self.encoder._get_feature_vector_attention_mask(
#                 hidden.shape[1],
#                 audio_mask
#             ).bool()

#         except Exception:

#             return F.interpolate(
#                 audio_mask.float().unsqueeze(1),
#                 size=hidden.shape[1],
#                 mode="nearest"
#             ).squeeze(1).bool()

#     def encode(self, audio, audio_mask):

#         hidden = self.encoder(
#             audio,
#             attention_mask=audio_mask
#         ).last_hidden_state

#         hidden = torch.nan_to_num(hidden)

#         fmask = self._frame_mask(
#             hidden,
#             audio_mask
#         )

#         pooled = self.pool(hidden, fmask)

#         emb = self.proj(pooled)

#         return emb

# # ============================================================
# # FUSION MODEL
# # ============================================================

# class FusionModel(nn.Module):

#     def __init__(self):

#         super().__init__()

#         self.gate = nn.Linear(
#             TEXT_PROJ_DIM + AUDIO_PROJ_DIM,
#             TEXT_PROJ_DIM + AUDIO_PROJ_DIM
#         )

#         self.contradiction_gate = nn.Sequential(
#             nn.Linear(TEXT_PROJ_DIM * 2, TEXT_PROJ_DIM),
#             nn.Sigmoid()
#         )

#         self.pre_residual = nn.Linear(
#             TEXT_PROJ_DIM + AUDIO_PROJ_DIM +
#             TEXT_PROJ_DIM + TEXT_PROJ_DIM,
#             FUSION_DIM
#         )

#         self.mlp = nn.Sequential(
#             nn.LayerNorm(FUSION_DIM),
#             nn.GELU(),
#             nn.Dropout(0.2),

#             nn.Linear(FUSION_DIM, FUSION_DIM),

#             nn.LayerNorm(FUSION_DIM),
#             nn.GELU(),
#             nn.Dropout(0.25),
#         )

#         self.classifier = nn.Linear(
#             FUSION_DIM,
#             2
#         )

#     def forward(self, text_emb, audio_emb):

#         combined = torch.cat([
#             text_emb,
#             audio_emb
#         ], dim=1)

#         gate = torch.sigmoid(
#             self.gate(combined)
#         )

#         gate_text = gate[:, :TEXT_PROJ_DIM]
#         gate_audio = gate[:, TEXT_PROJ_DIM:]

#         interaction_mul = text_emb * audio_emb

#         interaction_diff = torch.abs(
#             text_emb - audio_emb
#         )

#         contradiction_weight = self.contradiction_gate(
#             torch.cat([text_emb, audio_emb], dim=1)
#         )

#         interaction_diff = (
#             contradiction_weight * interaction_diff
#         )

#         combined = torch.cat([
#             gate_text * text_emb,
#             gate_audio * audio_emb,
#             interaction_mul,
#             interaction_diff
#         ], dim=1)

#         fused = self.pre_residual(combined)

#         fused = fused + self.mlp(fused)

#         logits = self.classifier(fused)

#         return logits

# # ============================================================
# # LOAD MODELS
# # ============================================================

# text_model = TextEncoder().to(DEVICE)
# audio_model = AudioEncoder().to(DEVICE)
# fusion_model = FusionModel().to(DEVICE)

# text_ckpt = torch.load(
#     TEXT_ENCODER_PATH,
#     map_location=DEVICE
# )

# text_model.load_state_dict(
#     text_ckpt,
#     strict=False
# )

# audio_ckpt = torch.load(
#     AUDIO_ENCODER_PATH,
#     map_location=DEVICE
# )

# audio_model.load_state_dict(
#     audio_ckpt,
#     strict=False
# )

# fusion_ckpt = torch.load(
#     FUSION_MODEL_PATH,
#     map_location=DEVICE
# )

# fusion_model.load_state_dict(
#     fusion_ckpt,
#     strict=False
# )

# text_model.eval()
# audio_model.eval()
# fusion_model.eval()

# print("Fusion system loaded successfully")

# # ============================================================
# # AUDIO LOADER
# # ============================================================

# def load_audio(path):

#     cleaned = process_file(path)

#     audio = torch.tensor(
#         cleaned,
#         dtype=torch.float32
#     )

#     mx = audio.abs().max()

#     if mx > 1e-8:
#         audio = audio / mx

#     audio = audio[:MAX_AUDIO_SAMPLES]

#     if audio.numel() < MIN_WAVLM_INPUT_SAMPLES:

#         audio = F.pad(
#             audio,
#             (
#                 0,
#                 MIN_WAVLM_INPUT_SAMPLES - audio.numel()
#             )
#         )

#     mask = torch.ones(
#         audio.shape[0],
#         dtype=torch.long
#     )

#     return (
#         audio.unsqueeze(0).to(DEVICE),
#         mask.unsqueeze(0).to(DEVICE)
#     )

# # ============================================================
# # TRANSCRIBE
# # ============================================================

# def transcribe_audio(path):

#     result = whisper_model.transcribe(
#         path,
#         verbose=False
#     )

#     return result["text"]

# # ============================================================
# # MAIN PREDICTION
# # ============================================================

# def predict_fusion_complete(audio_path):
  
#     # ========================================================
#     # TRANSCRIBE
#     # ========================================================

#     transcript = transcribe_audio(
#         audio_path
#     )

#     cleaned_text = transcript.strip()

#     # ========================================================
#     # LOAD AUDIO
#     # ========================================================

#     audio, audio_mask = load_audio(
#         audio_path
#     )

#     # ========================================================
#     # TOKENIZE TEXT
#     # ========================================================

#     enc = tokenizer(
#         cleaned_text,
#         padding="max_length",
#         truncation=True,
#         max_length=MAX_LEN,
#         return_tensors="pt"
#     )

#     ids = enc["input_ids"].to(DEVICE)

#     mask = enc["attention_mask"].to(DEVICE)

#     # ========================================================
#     # INFERENCE
#     # ========================================================

#     with torch.no_grad():

#         # ----------------------------------------------------
#         # TEXT EMBEDDING
#         # ----------------------------------------------------

#         text_emb = text_model.encode(
#             ids,
#             mask
#         )

#         # ----------------------------------------------------
#         # SENTIMENT
#         # ----------------------------------------------------

#         sentiment_logits = text_model.predict_sentiment(
#             ids,
#             mask
#         )

#         sent_probs = torch.softmax(
#             sentiment_logits,
#             dim=-1
#         )[0]

#         sent_pred = torch.argmax(
#             sent_probs
#         ).item()

#         sentiment_label = (
#             "Positive"
#             if sent_pred == 1
#             else "Negative"
#         )

#         sentiment_result = {

#             "label": sentiment_label,

#             "confidence": float(
#                 sent_probs[sent_pred]
#             ),

#             "probabilities": {

#                 "negative": float(
#                     sent_probs[0]
#                 ),

#                 "positive": float(
#                     sent_probs[1]
#                 )
#             }
#         }

#         # ----------------------------------------------------
#         # AUDIO EMBEDDING
#         # ----------------------------------------------------

#         audio_emb = audio_model.encode(
#             audio,
#             audio_mask
#         )

#         # ----------------------------------------------------
#         # FUSION
#         # ----------------------------------------------------

#         logits = fusion_model(
#             text_emb,
#             audio_emb
#         )

#         probs = torch.softmax(
#             logits,
#             dim=-1
#         )[0]

#         pred = torch.argmax(
#             probs
#         ).item()

#     # ========================================================
#     # LABEL
#     # ========================================================

#     prediction_label = (
#         "Depressed"
#         if pred == 1
#         else "Non-Depressed"
#     )

#     fusion_prediction = {

#         "prediction": prediction_label,

#         "confidence": float(
#             probs[pred]
#         ),

#         "probabilities": {

#             "non_depressed": float(
#                 probs[0]
#             ),

#             "depressed": float(
#                 probs[1]
#             )
#         }
#     }

#     # ========================================================
#     # FINAL RESPONSE
#     # ========================================================

#     return {

#         "transcript": transcript,

#         "cleaned_text": cleaned_text,

#         "fusion_prediction": fusion_prediction,

#         "sentiment": sentiment_result
#     }