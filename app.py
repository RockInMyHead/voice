#!/usr/bin/env python3
"""
Универсальный TTS API сервис
Поддерживает множественные модели, языки и голоса
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
import torch
import numpy as np
import soundfile as sf
from pathlib import Path
import time
import uuid
import re
import os
import logging
import threading
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Universal TTS API Service",
    description="Универсальный API для озвучки текста с множеством моделей и голосов",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Директория для временных файлов
TEMP_DIR = Path("temp_audio")
TEMP_DIR.mkdir(exist_ok=True)

# Кэш моделей
model_cache: Dict[str, Any] = {}
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Глобальные переменные
START_TIME = time.time()
model_lock = threading.Lock()
tts_semaphore = asyncio.Semaphore(1)

# Настройки эмоций
EMOTION_PRESETS = {
    "neutral": {"speed": 1.0, "pause": 0.3},
    "happy":   {"speed": 1.1, "pause": 0.2},
    "sad":     {"speed": 0.9, "pause": 0.5},
    "angry":   {"speed": 1.15, "pause": 0.15},
}

# ThreadPool для GPU - только 1 worker
executor = ThreadPoolExecutor(max_workers=1)

logger.info(f"TTS device: {device}")
if torch.cuda.is_available():
    logger.info(f"CUDA device: {torch.cuda.get_device_name(0)}")
    logger.info(f"CUDA memory: {torch.cuda.get_device_properties(0).total_memory // 1024**3}GB")

# Конфигурация моделей
MODEL_CONFIGS = {
    "silero_ru": {
        "repo": "snakers4/silero-models",
        "model": "silero_tts",
        "language": "ru",
        "model_id": "v5_1_ru",
        "voices": ["eugene", "aidar", "xenia", "baya", "kseniya", "random"],
        "default_voice": "eugene",
        "sample_rate": 48000,
        "max_text_length": 5000
    },
    "silero_en": {
        "repo": "snakers4/silero-models",
        "model": "silero_tts",
        "language": "en",
        "model_id": "v4_en",
        "voices": ["en_0", "en_1", "en_2", "en_3", "en_4", "en_5", "en_6", "en_7", "en_8", "en_9"],
        "default_voice": "en_0",
        "sample_rate": 48000,
        "max_text_length": 5000
    },
    "silero_es": {
        "repo": "snakers4/silero-models",
        "model": "silero_tts",
        "language": "es",
        "model_id": "v4_es",
        "voices": ["es_0", "es_1", "es_2"],
        "default_voice": "es_0",
        "sample_rate": 48000,
        "max_text_length": 5000
    },
    "silero_fr": {
        "repo": "snakers4/silero-models",
        "model": "silero_tts",
        "language": "fr",
        "model_id": "v4_fr",
        "voices": ["fr_0", "fr_1", "fr_2", "fr_3", "fr_4"],
        "default_voice": "fr_0",
        "sample_rate": 48000,
        "max_text_length": 5000
    },
    "silero_de": {
        "repo": "snakers4/silero-models",
        "model": "silero_tts",
        "language": "de",
        "model_id": "v3_de",
        "voices": ["de_0", "de_1", "de_2", "de_3", "de_4", "de_5", "de_6"],
        "default_voice": "de_0",
        "sample_rate": 48000,
        "max_text_length": 5000
    }
}

class TTSRequest(BaseModel):
    """Модель запроса для озвучки текста"""
    text: str = Field(..., min_length=1, description="Текст для озвучки")
    model: str = Field("silero_ru", description="Модель TTS для использования")
    voice: Optional[str] = Field(None, description="Голос для озвучки (если не указан, используется по умолчанию)")
    speed: Optional[float] = Field(1.0, ge=0.1, le=3.0, description="Коэффициент скорости")
    emotion: Optional[str] = Field("neutral", description="Эмоциональная окраска (neutral, happy, sad, angry)")
    pause_between_sentences: Optional[float] = Field(0.3, ge=0.0, le=2.0, description="Пауза между предложениями в секундах")

    @validator('model')
    def validate_model(cls, v):
        if v not in MODEL_CONFIGS:
            available = list(MODEL_CONFIGS.keys())
            raise ValueError(f"Модель '{v}' не поддерживается. Доступные: {available}")
        return v

    @validator('voice')
    def validate_voice(cls, v, values):
        if 'model' in values and v is not None:
            model_config = MODEL_CONFIGS[values['model']]
            if v not in model_config['voices']:
                raise ValueError(f"Голос '{v}' не поддерживается для модели '{values['model']}'. Доступные: {model_config['voices']}")
        return v

    @validator('text')
    def validate_text(cls, v, values):
        if 'model' in values:
            model_config = MODEL_CONFIGS[values['model']]
            if len(v) > model_config['max_text_length']:
                raise ValueError(f"Текст слишком длинный. Максимум {model_config['max_text_length']} символов")
        return v

    class Config:
        schema_extra = {
            "example": {
                "text": "Привет, как дела? Это тест нашего API для озвучки текста на русском языке.",
                "model": "silero_ru",
                "voice": "eugene",
                "speed": 0.95,
                "emotion": "neutral",
                "pause_between_sentences": 0.3
            }
        }

class TTSResponse(BaseModel):
    """Модель ответа"""
    success: bool
    message: str
    file_url: Optional[str] = None
    duration: Optional[float] = None
    processing_time: Optional[float] = None
    model_used: Optional[str] = None
    voice_used: Optional[str] = None
    text_length: Optional[int] = None
    file_size: Optional[int] = None

class ModelInfo(BaseModel):
    """Информация о модели"""
    name: str
    language: str
    voices: List[str]
    default_voice: str
    max_text_length: int
    sample_rate: int

def load_model(model_name: str):
    """Загрузка модели TTS (с кэшированием и блокировкой)"""
    if model_name in model_cache:
        return model_cache[model_name]

    with model_lock:
        # Double-check после блокировки
        if model_name in model_cache:
            return model_cache[model_name]

        if model_name not in MODEL_CONFIGS:
            raise ValueError(f"Модель {model_name} не поддерживается")

        config = MODEL_CONFIGS[model_name]
        logger.info(f"🔄 Загрузка модели {model_name}...")

        start_time = time.time()
        try:
            model, _ = torch.hub.load(
                repo_or_dir=config["repo"],
                model=config["model"],
                language=config["language"],
                speaker=config["model_id"],
                verbose=False,
                trust_repo=True
            )
            model.to(device)
            model.eval()  # Режим оценки для стабильности
            model_cache[model_name] = model

            load_time = time.time() - start_time
            logger.info(f"Модель {model_name} загружена за {load_time:.2f} сек")
            return model
        except Exception as e:
            logger.error(f"Ошибка загрузки модели {model_name}: {e}")
            raise

def split_text_into_chunks(text: str, max_length: int = 800) -> List[str]:
    """Разбивает длинный текст на части"""
    # Сначала пробуем разбить по абзацам
    paragraphs = text.split('\n\n')
    chunks = []

    for paragraph in paragraphs:
        if len(paragraph) <= max_length:
            if paragraph.strip():
                chunks.append(paragraph.strip())
        else:
            # Разбиваем по предложениям
            sentences = re.split(r'(?<=[.!?])\s+', paragraph)
            current_chunk = ""

            for sentence in sentences:
                if len(current_chunk + sentence) <= max_length:
                    current_chunk += sentence + " "
                else:
                    if current_chunk.strip():
                        chunks.append(current_chunk.strip())
                    current_chunk = sentence + " "

            if current_chunk.strip():
                chunks.append(current_chunk.strip())

    return chunks

def split_text_by_sentences(text: str, pause_duration: float) -> List[Dict[str, Any]]:
    """Разбивает текст на предложения с паузами"""
    # Разбиваем на предложения
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    result = []
    for i, sentence in enumerate(sentences):
        if sentence.strip():
            result.append({
                "text": sentence.strip(),
                "pause_after": pause_duration if i < len(sentences) - 1 else 0.0
            })

    return result

def generate_audio(text: str, model_name: str, voice: str, speed: float = 1.0,
                  emotion: str = "neutral", pause_between_sentences: float = 0.3) -> tuple:
    """Генерация аудио из текста с расширенными параметрами"""
    start_time = time.time()

    # Получаем конфигурацию модели
    if model_name not in MODEL_CONFIGS:
        raise ValueError(f"Модель {model_name} не поддерживается")

    config = MODEL_CONFIGS[model_name]

    # Загружаем модель
    model = load_model(model_name)

    # Определяем голос
    if voice is None:
        voice = config["default_voice"]

    # Применяем настройки эмоций
    preset = EMOTION_PRESETS.get(emotion, EMOTION_PRESETS["neutral"])
    speed *= preset["speed"]
    pause_between_sentences = preset["pause"]

    # Корректируем speed чтобы не выйти за лимиты после применения эмоций
    speed = max(0.1, min(speed, 3.0))

    # Разбиваем текст на предложения с паузами
    sentences = split_text_by_sentences(text, pause_between_sentences)

    # Генерация аудио по предложениям
    audio_parts = []
    total_chars = 0

    for sentence_data in sentences:
        sentence = sentence_data["text"]
        pause_after = sentence_data["pause_after"]

        if sentence:
            # GPU-безопасная генерация
            with torch.inference_mode():
                sentence_audio = model.apply_tts(
                    text=sentence,
                    speaker=voice,
                    sample_rate=config["sample_rate"],
                    put_accent=True,
                    put_yo=True,
                )

            # Преобразуем в правильную форму
            if sentence_audio.dim() == 1:
                sentence_audio = sentence_audio.unsqueeze(0)
            audio_parts.append(sentence_audio)
            total_chars += len(sentence)

            # Добавляем паузу после предложения
            if pause_after > 0:
                pause_samples = int(pause_after * config["sample_rate"])
                silence = torch.zeros(1, pause_samples, dtype=torch.float32)
                audio_parts.append(silence)

    # Объединяем все части
    if not audio_parts:
        raise ValueError("Не удалось сгенерировать аудио")

    audio = torch.cat(audio_parts, dim=1)

    # Преобразуем в numpy
    wav = audio.detach().cpu().numpy()
    if wav.ndim == 2:
        wav = wav.squeeze()

    # Dithering для лучшего качества PCM16
    dither = np.random.uniform(-1e-5, 1e-5, size=wav.shape)
    wav = wav + dither

    # Безопасный PCM16
    wav = np.clip(wav, -1.0, 1.0)

    # Применяем изменение скорости без FFT-артефактов
    if speed != 1.0:
        try:
            import librosa
            wav = librosa.effects.time_stretch(wav, rate=speed)
        except ImportError:
            # Fallback to scipy если librosa не установлен
            from scipy import signal
            stretch_factor = 1.0 / speed
            wav = signal.resample(wav, int(len(wav) * stretch_factor))

    processing_time = time.time() - start_time
    duration = len(wav) / config["sample_rate"]

    # GPU memory cleanup для предотвращения leaks
    if device.type == "cuda":
        torch.cuda.synchronize()
        torch.cuda.empty_cache()

    return wav, duration, processing_time, config["sample_rate"], total_chars

def cleanup_old_files():
    """Очистка старых временных файлов (старше 1 часа)"""
    current_time = time.time()
    for file_path in TEMP_DIR.glob("*.wav"):
        if current_time - file_path.stat().st_mtime > 3600:  # 1 час
            try:
                file_path.unlink()
            except:
                pass

@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске"""
    cleanup_old_files()

    # Прогрев моделей для ускорения первого запроса
    logger.info("🔥 Прогрев моделей TTS...")
    for model_name in MODEL_CONFIGS:
        try:
            load_model(model_name)
            logger.info(f"✅ Модель {model_name} прогрета")
        except Exception as e:
            logger.error(f"❌ Не удалось прогреть {model_name}: {e}")

    logger.info("🚀 TTS сервис готов к работе!")

@app.get("/")
async def root():
    """Корневой эндпоинт"""
    gpu_status = "CUDA available" if torch.cuda.is_available() else "CPU only"

    return {
        "message": "Universal TTS API Service",
        "version": "2.0.0",
        "docs": "/docs",
        "models": list(MODEL_CONFIGS.keys()),
        "status": "running",
        "cache_size": len(model_cache),
        "device": str(device),
        "gpu_status": gpu_status,
        "supported_languages": list(set(config["language"] for config in MODEL_CONFIGS.values())),
        "total_voices": sum(len(config["voices"]) for config in MODEL_CONFIGS.values())
    }

@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    gpu_info = {}
    if torch.cuda.is_available():
        props = torch.cuda.get_device_properties(0)
        allocated = torch.cuda.memory_allocated(0)
        reserved = torch.cuda.memory_reserved(0)

        gpu_info = {
            "gpu_name": torch.cuda.get_device_name(0),
            "total_gb": props.total_memory // 1024**3,
            "allocated_gb": allocated // 1024**3,
            "reserved_gb": reserved // 1024**3,
            "free_gb": (props.total_memory - reserved) // 1024**3,
        }

    return {
        "status": "healthy",
        "timestamp": time.time(),
        "uptime_seconds": time.time() - START_TIME,
        "models_loaded": list(model_cache.keys()),
        "temp_files_count": len(list(TEMP_DIR.glob("*.wav"))),
        "device": str(device),
        "gpu_info": gpu_info if gpu_info else None
    }

@app.get("/stats")
async def get_stats():
    """Статистика использования"""
    total_files = len(list(TEMP_DIR.glob("*.wav")))
    total_size = sum(os.path.getsize(f) for f in TEMP_DIR.glob("*.wav")) if total_files > 0 else 0

    return {
        "temp_files": total_files,
        "total_size_mb": total_size / (1024 * 1024) if total_size > 0 else 0,
        "models_cached": len(model_cache),
        "uptime_seconds": time.time() - START_TIME,
        "device": str(device),
        "cuda_available": torch.cuda.is_available(),
        "cuda_memory_gb": torch.cuda.get_device_properties(0).total_memory // 1024**3 if torch.cuda.is_available() else 0
    }

@app.get("/models")
async def get_models():
    """Получить список доступных моделей"""
    models_info = {}
    for name, config in MODEL_CONFIGS.items():
        models_info[name] = ModelInfo(
            name=name,
            language=config["language"],
            voices=config["voices"],
            default_voice=config["default_voice"],
            max_text_length=config["max_text_length"],
            sample_rate=config["sample_rate"]
        )

    return {"models": models_info, "count": len(MODEL_CONFIGS)}

@app.get("/voices")
async def get_voices():
    """Получить список доступных голосов (устаревший эндпоинт)"""
    return {
        "voices": MODEL_CONFIGS["silero_ru"]["voices"],
        "default": MODEL_CONFIGS["silero_ru"]["default_voice"],
        "count": len(MODEL_CONFIGS["silero_ru"]["voices"]),
        "note": "Используйте /models для получения полной информации о моделях"
    }

@app.post("/tts", response_model=TTSResponse)
async def text_to_speech(request: TTSRequest, background_tasks: BackgroundTasks):
    """Озвучить текст"""
    try:
        # Генерация уникального ID для файла
        file_id = str(uuid.uuid4())
        output_file = TEMP_DIR / f"{file_id}.wav"

        # Ограничение одновременных TTS-запросов для GPU stability
        async with tts_semaphore:
            # Генерация аудио
            audio_data, duration, processing_time, sample_rate, text_length = await asyncio.get_event_loop().run_in_executor(
                executor,
                generate_audio,
                request.text,
                request.model,
                request.voice,
                request.speed,
                request.emotion,
                request.pause_between_sentences
            )

        # Сохранение файла
        sf.write(output_file, audio_data, sample_rate, subtype="PCM_16")
        file_size = os.path.getsize(output_file)

        # Определяем использованные параметры
        model_config = MODEL_CONFIGS[request.model]
        voice_used = request.voice or model_config["default_voice"]

        # Добавляем задачу очистки в фоне
        background_tasks.add_task(cleanup_old_files)

        return TTSResponse(
            success=True,
            message="Аудио успешно сгенерировано",
            file_url=f"/audio/{file_id}.wav",
            duration=duration,
            processing_time=processing_time,
            model_used=request.model,
            voice_used=voice_used,
            text_length=text_length,
            file_size=file_size
        )

    except Exception as e:
        logger.error(f"Ошибка генерации: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка генерации: {str(e)}")

@app.get("/audio/{file_id}.wav")
async def get_audio(file_id: str):
    """Получить аудиофайл"""
    file_path = TEMP_DIR / f"{file_id}.wav"

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")

    return FileResponse(
        path=file_path,
        media_type="audio/wav",
        filename=f"tts_{file_id}.wav"
    )

@app.delete("/cleanup")
async def cleanup_temp_files():
    """Очистить временные файлы"""
    cleanup_old_files()
    return {"message": "Временные файлы очищены"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
