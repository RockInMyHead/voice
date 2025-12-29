#!/usr/bin/env python3
"""
Практические примеры работы с TTS API
"""

import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_basic_tts():
    """Базовый тест озвучки"""
    print("🎤 Базовый тест TTS...")

    payload = {
        "text": "Привет! Это тест нашего TTS API.",
        "model": "silero_ru",
        "voice": "eugene"
    }

    response = requests.post(f"{API_BASE}/tts", json=payload)

    if response.status_code == 200:
        data = response.json()
        print("✅ Успешно!"        print(f"   Длительность: {data['duration']:.2f} сек")
        print(f"   Файл: {data['file_url']}")
        return data['file_url']
    else:
        print(f"❌ Ошибка: {response.status_code}")
        print(f"   {response.text}")
        return None

def test_multiple_languages():
    """Тест разных языков"""
    print("\n🌍 Тест разных языков...")

    languages = {
        "Русский": ("Здравствуйте! Как ваши дела?", "silero_ru", "eugene"),
        "English": ("Hello! How are you?", "silero_en", "en_0"),
        "Español": ("¡Hola! ¿Cómo estás?", "silero_es", "es_0"),
        "Français": ("Bonjour! Comment allez-vous?", "silero_fr", "fr_0"),
        "Deutsch": ("Hallo! Wie geht es dir?", "silero_de", "de_0")
    }

    for lang, (text, model, voice) in languages.items():
        payload = {"text": text, "model": model, "voice": voice}
        response = requests.post(f"{API_BASE}/tts", json=payload)

        if response.status_code == 200:
            data = response.json()
            print(f"✅ {lang}: {data['duration']:.2f} сек")
        else:
            print(f"❌ {lang}: ошибка {response.status_code}")

def test_emotions():
    """Тест эмоциональных настроек"""
    print("\n😊 Тест эмоций...")

    emotions = ["neutral", "happy", "sad", "angry"]
    text = "Привет! Как настроение?"

    for emotion in emotions:
        payload = {
            "text": text,
            "model": "silero_ru",
            "emotion": emotion
        }

        response = requests.post(f"{API_BASE}/tts", json=payload)

        if response.status_code == 200:
            data = response.json()
            print(f"✅ {emotion}: {data['duration']:.2f} сек, скорость: {data.get('speed', 1.0)}")
        else:
            print(f"❌ {emotion}: ошибка {response.status_code}")

def test_speed_variations():
    """Тест разных скоростей"""
    print("\n⚡ Тест скоростей...")

    speeds = [0.5, 0.8, 1.0, 1.2, 1.5]
    text = "Это тест скорости речи."

    for speed in speeds:
        payload = {
            "text": text,
            "model": "silero_ru",
            "speed": speed
        }

        response = requests.post(f"{API_BASE}/tts", json=payload)

        if response.status_code == 200:
            data = response.json()
            print(".2f"        else:
            print(f"❌ Скорость {speed}: ошибка {response.status_code}")

def test_long_text():
    """Тест длинного текста"""
    print("\n📖 Тест длинного текста...")

    long_text = """
    Я с тобой. То, что ты сейчас чувствуешь, — действительно тяжело, и в этом нет ничего «неправильного» или постыдного.
    Тревога не означает слабость — она означает, что твоя психика пытается защитить тебя.

    Важно вот что: ты в безопасности прямо сейчас. Тревога создаёт ощущение угрозы, но ощущение — не равно реальность.
    Это состояние, а не приговор, и оно обратимо.

    Давай немного замедлимся. Сделай мягкий вдох носом… и длинный, спокойный выдох ртом.
    """

    payload = {
        "text": long_text.strip(),
        "model": "silero_ru",
        "voice": "eugene",
        "emotion": "neutral",
        "pause_between_sentences": 0.4
    }

    start_time = time.time()
    response = requests.post(f"{API_BASE}/tts", json=payload, timeout=60)

    if response.status_code == 200:
        data = response.json()
        total_time = time.time() - start_time
        print(".2f"        print(".1f"    else:
        print(f"❌ Ошибка: {response.status_code}")
        print(f"   {response.text}")

def check_health():
    """Проверка здоровья системы"""
    print("\n🏥 Проверка здоровья...")

    try:
        health = requests.get(f"{API_BASE}/health").json()
        print(f"✅ Статус: {health['status']}")
        print(".2f"        print(f"   Загружено моделей: {len(health['models_loaded'])}")

        if health.get('gpu_info'):
            gpu = health['gpu_info']
            print(f"   GPU: {gpu['gpu_name']}")
            print(f"   Память: {gpu['allocated_gb']}/{gpu['total_gb']} GB")
        else:
            print("   Режим: CPU")

    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")

def main():
    """Основная функция тестирования"""
    print("🚀 ТЕСТИРОВАНИЕ TTS API")
    print("=" * 50)

    # Проверяем доступность сервера
    try:
        response = requests.get(f"{API_BASE}", timeout=5)
        if response.status_code != 200:
            print(f"❌ Сервер не доступен (код {response.status_code})")
            print("💡 Запустите сервер: python run_server.py")
            return
    except:
        print("❌ Сервер не запущен!")
        print("💡 Запустите сервер: python run_server.py")
        return

    # Запускаем тесты
    check_health()
    test_basic_tts()
    test_multiple_languages()
    test_emotions()
    test_speed_variations()
    test_long_text()

    print("\n🎉 Тестирование завершено!")
    print("📖 Подробная документация: http://localhost:8000/docs")

if __name__ == "__main__":
    main()
