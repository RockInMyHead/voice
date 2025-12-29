# 🚀 Быстрый старт TTS API

## Установка и запуск

```bash
# 1. Запуск сервера
python run_server.py

# 2. Проверка работоспособности
python quick_test.py "Привет, мир!"
```

## Основные команды

### Простая озвучка
```bash
# Русский (по умолчанию)
curl -X POST "http://localhost:8000/tts" \
     -H "Content-Type: application/json" \
     -d '{"text": "Привет, мир!"}'

# Английский
curl -X POST "http://localhost:8000/tts" \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello world!", "model": "silero_en"}'
```

### Скачивание аудио
```bash
# Получить URL из ответа и скачать
curl -O "http://localhost:8000/audio/YOUR_FILE_ID.wav"
```

## Популярные параметры

| Параметр | Описание | Пример |
|----------|----------|--------|
| `model` | Язык модели | `"silero_en"`, `"silero_ru"` |
| `voice` | Голос | `"eugene"`, `"en_0"`, `"aidar"` |
| `speed` | Скорость (0.1-3.0) | `0.9`, `1.2` |
| `emotion` | Эмоция | `"happy"`, `"sad"`, `"angry"` |
| `pause_between_sentences` | Пауза между предложениями | `0.3`, `0.5` |

## Примеры использования

### Python
```python
import requests

# Простой запрос
response = requests.post("http://localhost:8000/tts",
    json={"text": "Привет!", "emotion": "happy"}
)
data = response.json()
print(f"Аудио готово: {data['file_url']}")
```

### Интерактивный режим
```bash
python quick_test.py
# Введите текст и используйте параметры:
# Привет! --model ru --emotion happy --speed 1.1
```

### Полное тестирование
```bash
python examples.py  # Тестирует все языки и возможности
```

## Документация

- **API Docs**: http://localhost:8000/docs
- **Подробное руководство**: `README.md`
- **Примеры кода**: `examples.py`

## Диагностика

```bash
# Проверка здоровья
curl http://localhost:8000/health

# Диагностика GPU
python check_cuda.py

# Статистика
curl http://localhost:8000/stats
```

## Горячие клавиши в интерактивном режиме

```
--model ru|en|es|fr|de    - Выбор языка
--voice [имя]            - Выбор голоса
--speed [0.1-3.0]        - Скорость речи
--emotion happy|sad|angry- Эмоциональная окраска
--pause [0.0-2.0]        - Пауза между предложениями
```

🚀 **Приятного использования!**
