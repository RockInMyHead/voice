#!/usr/bin/env python3
"""
Скрипт для тестирования TTS API
"""

import requests
import json
import time

API_BASE = "http://localhost:8000"

def test_api():
    """Тестирование API"""
    print("🧪 ТЕСТИРОВАНИЕ УНИВЕРСАЛЬНОГО TTS API")
    print("=" * 50)

    # Тест 1: Получение списка моделей
    print("\n1️⃣ Получение списка моделей...")
    try:
        response = requests.get(f"{API_BASE}/models")
        if response.status_code == 200:
            models_data = response.json()
            print("✅ Доступные модели:"            for name, model_info in models_data["models"].items():
                print(f"   • {name}: {model_info['language']} ({len(model_info['voices'])} голосов)")
                print(f"     Голоса: {', '.join(model_info['voices'][:3])}...")
        else:
            print(f"❌ Ошибка: {response.status_code}")
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")

    # Тест 2: Озвучка текста
    print("\n2️⃣ Озвучка текста...")
    test_text = "Привет! Это тест нашего универсального API для озвучки текста."

    payload = {
        "text": test_text,
        "model": "silero_ru",
        "voice": "eugene",
        "speed": 0.95,
        "pause_between_sentences": 0.3
    }

    try:
        print(f"📝 Текст: {test_text[:50]}...")
        print(f"🎤 Модель: {payload['model']}")
        print(f"🎤 Голос: {payload['voice']}")
        print(f"⚡ Скорость: {payload['speed']}")

        start_time = time.time()
        response = requests.post(f"{API_BASE}/tts", json=payload)
        request_time = time.time() - start_time

        if response.status_code == 200:
            result = response.json()
            print("✅ Ответ получен:"            print(f"   📁 URL файла: {result['file_url']}")
            print(f"   ⏱️ Длительность аудио: {result['duration']:.2f} сек")
            print(f"   ⚡ Время обработки: {result['processing_time']:.2f} сек")
            print(f"   🎯 Модель: {result['model_used']}")
            print(f"   🎤 Голос: {result['voice_used']}")
            print(f"   📊 Символов: {result['text_length']}")
            print(f"   📏 Размер файла: {result['file_size']} байт")
            print(f"   🌐 Время запроса: {request_time:.2f} сек")

            # Скачиваем файл для проверки
            if result['file_url']:
                file_url = f"{API_BASE}{result['file_url']}"
                print(f"\n📥 Скачивание файла: {file_url}")

                audio_response = requests.get(file_url)
                if audio_response.status_code == 200:
                    filename = f"test_output_{int(time.time())}.wav"
                    with open(filename, 'wb') as f:
                        f.write(audio_response.content)
                    print(f"✅ Файл сохранен: {filename}")
                    print(f"   📏 Размер: {len(audio_response.content)} байт")
                else:
                    print(f"❌ Ошибка скачивания: {audio_response.status_code}")

        else:
            print(f"❌ Ошибка: {response.status_code}")
            print(f"   Ответ: {response.text}")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

    # Тест 3: Тест с разными моделями
    print("\n3️⃣ Тестирование разных моделей...")
    models_to_test = ["silero_ru", "silero_en"]

    for model in models_to_test:
        try:
            config = MODEL_CONFIGS[model]
            payload = {
                "text": f"Hello, this is a test of the {model} model!" if model == "silero_en" else f"Привет, это тест модели {model}!",
                "model": model,
                "voice": config["default_voice"],
                "speed": 1.0
            }

            response = requests.post(f"{API_BASE}/tts", json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {model}: {result['duration']:.2f} сек")
            else:
                print(f"❌ {model}: ошибка {response.status_code}")

        except Exception as e:
            print(f"❌ {model}: {e}")

    print("\n🎉 Тестирование завершено!")

def test_long_text():
    """Тест с длинным текстом"""
    print("\n📖 ТЕСТ С ДЛИННЫМ ТЕКСТОМ")
    print("=" * 30)

    long_text = """Я с тобой. То, что ты сейчас чувствуешь, — действительно тяжело, и в этом нет ничего неправильного или постыдного. Тревога не означает слабость — она означает, что твоя психика пытается защитить тебя.

Важно вот что: ты в безопасности прямо сейчас. Тревога создаёт ощущение угрозы, но ощущение — не равно реальность. Это состояние, а не приговор, и оно обратимо.

Давай немного замедлимся. Сделай мягкий вдох носом… и длинный, спокойный выдох ртом.

Не для того, чтобы «убрать» тревогу, а чтобы дать телу сигнал: я не один, со мной всё в порядке."""

    try:
        payload = {
            "text": long_text,
            "voice": "eugene",
            "speed": 0.93,
            "slow_down": True
        }

        print(f"📝 Длина текста: {len(long_text)} символов")
        print("🎯 Используется специальный режим замедления"

        start_time = time.time()
        response = requests.post(f"{API_BASE}/tts", json=payload, timeout=60)
        total_time = time.time() - start_time

        if response.status_code == 200:
            result = response.json()
            print("✅ Длинный текст обработан:"            print(f"   ⏱️ Длительность аудио: {result['duration']:.2f} сек")
            print(f"   ⚡ Время генерации: {result['processing_time']:.2f} сек")
            print(f"   🌐 Общее время: {total_time:.2f} сек")

            # Скачиваем файл
            if result['file_url']:
                file_url = f"{API_BASE}{result['file_url']}"
                audio_response = requests.get(file_url)
                if audio_response.status_code == 200:
                    filename = f"long_text_output_{int(time.time())}.wav"
                    with open(filename, 'wb') as f:
                        f.write(audio_response.content)
                    print(f"✅ Файл сохранен: {filename}")
        else:
            print(f"❌ Ошибка: {response.status_code}")
            print(f"   {response.text}")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    # Основное тестирование
    test_api()

    # Тест с длинным текстом
    test_long_text()

    print("\n💡 СОВЕТЫ:")
    print("• API сервер должен быть запущен: python app.py")
    print("• Для продакшена используйте Gunicorn или Docker")
    print("• Документация доступна: http://localhost:8000/docs")
