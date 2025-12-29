#!/usr/bin/env python3
"""
Быстрое интерактивное тестирование TTS API
"""

import requests
import json
import os

API_BASE = "http://localhost:8000"

def check_server():
    """Проверка доступности сервера"""
    try:
        response = requests.get(f"{API_BASE}", timeout=3)
        return response.status_code == 200
    except:
        return False

def tts_request(text, **kwargs):
    """Универсальный запрос к TTS API"""
    payload = {"text": text}
    payload.update(kwargs)

    try:
        response = requests.post(f"{API_BASE}/tts", json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()
            print("✅ Аудио сгенерировано!"            print(f"   📏 Длительность: {data['duration']:.2f} сек")
            print(f"   🎤 Модель: {data['model_used']}")
            print(f"   🎵 Голос: {data['voice_used']}")
            print(f"   ⚡ Скорость: {getattr(payload, 'speed', 1.0)}")
            print(f"   📁 URL: {data['file_url']}")

            # Скачиваем файл
            audio_url = f"{API_BASE}{data['file_url']}"
            filename = f"tts_output_{int(data['processing_time'] * 1000)}ms.wav"

            audio_response = requests.get(audio_url)
            if audio_response.status_code == 200:
                with open(filename, 'wb') as f:
                    f.write(audio_response.content)
                print(f"   💾 Сохранено: {filename}")
                print(f"   📊 Размер: {len(audio_response.content)} байт")

                # Пытаемся открыть файл
                try:
                    os.system(f"open {filename}")  # macOS
                except:
                    pass

            return True
        else:
            error = response.json()
            print(f"❌ Ошибка {response.status_code}: {error.get('detail', 'Неизвестная ошибка')}")
            return False

    except Exception as e:
        print(f"❌ Ошибка соединения: {e}")
        return False

def interactive_mode():
    """Интерактивный режим"""
    print("🎤 ИНТЕРАКТИВНЫЙ РЕЖИМ TTS API")
    print("=" * 40)
    print("Введите текст для озвучки (или 'exit' для выхода)")
    print("Используйте --help для справки")
    print()

    while True:
        try:
            text = input("🎯 Текст: ").strip()

            if text.lower() in ['exit', 'quit', 'q']:
                break

            if text == '--help':
                print("""
📋 ДОСТУПНЫЕ КОМАНДЫ:
--model ru|en|es|fr|de    - Выбор языка
--voice [имя голоса]     - Выбор голоса
--speed [0.1-3.0]        - Скорость речи
--emotion happy|sad|angry- Эмоциональная окраска
--pause [0.0-2.0]        - Пауза между предложениями

Примеры:
--model en --voice en_0 --speed 1.2 --emotion happy
--model ru --voice aidar --speed 0.9
                """)
                continue

            # Парсим параметры
            parts = text.split()
            params = {}
            text_parts = []

            i = 0
            while i < len(parts):
                if parts[i].startswith('--'):
                    cmd = parts[i][2:]  # убираем --
                    if i + 1 < len(parts) and not parts[i + 1].startswith('--'):
                        value = parts[i + 1]
                        i += 2

                        # Преобразуем параметры
                        if cmd == 'model':
                            model_map = {'ru': 'silero_ru', 'en': 'silero_en',
                                       'es': 'silero_es', 'fr': 'silero_fr', 'de': 'silero_de'}
                            params['model'] = model_map.get(value, f'silero_{value}')
                        elif cmd == 'speed':
                            params['speed'] = float(value)
                        elif cmd == 'pause':
                            params['pause_between_sentences'] = float(value)
                        elif cmd in ['voice', 'emotion']:
                            params[cmd] = value
                    else:
                        i += 1
                else:
                    text_parts.append(parts[i])
                    i += 1

            final_text = ' '.join(text_parts)
            if not final_text:
                print("❌ Введите текст для озвучки")
                continue

            print(f"📝 Озвучиваем: {final_text}")
            if params:
                print(f"⚙️  Параметры: {params}")

            tts_request(final_text, **params)
            print()

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            continue

    print("\n👋 До свидания!")

def quick_examples():
    """Быстрые примеры"""
    print("⚡ БЫСТРЫЕ ПРИМЕРЫ")
    print("=" * 30)

    examples = [
        ("Привет, мир!", {}),
        ("Hello world!", {"model": "silero_en"}),
        ("¡Hola mundo!", {"model": "silero_es", "voice": "es_0"}),
        ("Привет!", {"emotion": "happy", "speed": 1.1}),
        ("Спокойной ночи", {"emotion": "sad", "speed": 0.8}),
    ]

    for text, params in examples:
        print(f"\n🎤 {text}")
        if params:
            print(f"   ⚙️  {params}")
        tts_request(text, **params)

def main():
    if not check_server():
        print("❌ Сервер TTS API не доступен!")
        print("💡 Запустите сервер командой:")
        print("   python run_server.py")
        print("   или")
        print("   docker-compose up -d")
        return

    print("✅ Сервер TTS API доступен!")

    if len(os.sys.argv) > 1:
        # Быстрые примеры
        if os.sys.argv[1] == '--examples':
            quick_examples()
        # Прямой текст
        else:
            text = ' '.join(os.sys.argv[1:])
            tts_request(text)
    else:
        # Интерактивный режим
        interactive_mode()

if __name__ == "__main__":
    main()
