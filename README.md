# Universal TTS API Service - Озвучка текста на множестве языков

Универсальный API сервис для озвучки текста с поддержкой множества моделей, языков и голосов.

## 🚀 Быстрый запуск

```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервера (рекомендуемый способ)
python run_server.py

# Или напрямую через uvicorn
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# Или через Python
python app.py
```

Сервер будет доступен по адресу: http://localhost:8000

## 🔍 Диагностика

```bash
# Проверка CUDA установки
python check_cuda.py

# Запуск автоматического тестирования API
python test_api.py
```

Это протестирует все основные функции API.

## 📖 Документация API

Откройте http://localhost:8000/docs для интерактивной документации Swagger UI.

## 🌍 Поддерживаемые модели и языки

### Русский язык (silero_ru)
- **Голоса:** eugene, aidar, xenia, baya, kseniya, random
- **По умолчанию:** eugene

### Английский язык (silero_en)
- **Голоса:** en_0, en_1, en_2, en_3, en_4, en_5, en_6, en_7, en_8, en_9
- **По умолчанию:** en_0

### Испанский язык (silero_es)
- **Голоса:** es_0, es_1, es_2
- **По умолчанию:** es_0

### Французский язык (silero_fr)
- **Голоса:** fr_0, fr_1, fr_2, fr_3, fr_4
- **По умолчанию:** fr_0

### Немецкий язык (silero_de)
- **Голоса:** de_0, de_1, de_2, de_3, de_4, de_5, de_6
- **По умолчанию:** de_0

## ⚡ Производительность

### GPU поддержка
- **Автоматическое определение:** CUDA / CPU
- **Прогрев моделей** при запуске для быстрого первого запроса
- **Оптимизированная генерация** с `torch.inference_mode()`
- **Мониторинг GPU** в `/health` и `/stats`
- **Предотвращение memory leaks** с автоматической очисткой
- **Semaphore** для предотвращения одновременных запросов

### Качество аудио
- **Безопасный PCM16** без клиппинга
- **Time-stretching без артефактов** через librosa
- **Настраиваемые паузы** между предложениями
- **Поддержка эмоций** с предустановками

## 🎤 Доступные голоса

- `eugene` - Мужской голос (по умолчанию)
- `aidar` - Мужской голос
- `xenia` - Женский голос
- `baya` - Женский голос
- `kseniya` - Женский голос

## 🔧 Использование API

### Озвучка текста

```bash
curl -X POST "http://localhost:8000/tts" \
     -H "Content-Type: application/json" \
     -d '{
       "text": "Привет, как дела?",
       "voice": "eugene",
       "speed": 0.95
     }'
```

**Пример ответа:**
```json
{
  "success": true,
  "message": "Аудио успешно сгенерировано",
  "file_url": "/audio/12345678-abcd-1234-5678-123456789abc.wav",
  "duration": 2.34,
  "processing_time": 1.23
}
```

### Получение аудиофайла

```bash
curl -O "http://localhost:8000/audio/12345678-abcd-1234-5678-123456789abc.wav"
```

## 📋 Параметры запроса

| Параметр | Тип | Обязательный | Описание | Пример |
|----------|-----|--------------|----------|--------|
| `text` | string | ✅ | Текст для озвучки | "Привет, как дела?" |
| `model` | string | ❌ | Модель TTS (по умолчанию: silero_ru) | "silero_en" |
| `voice` | string | ❌ | Голос для озвучки | "aidar" |
| `speed` | float | ❌ | Скорость (0.1-3.0, по умолчанию: 1.0) | 0.95 |
| `emotion` | string | ❌ | Эмоциональная окраска | "neutral", "happy", "sad", "angry" |
| `pause_between_sentences` | float | ❌ | Пауза между предложениями (0.0-2.0 сек) | 0.3 |

### Эмоциональные предустановки

| Эмоция | Скорость | Пауза | Эффект |
|--------|----------|-------|--------|
| `neutral` | 1.0x | 0.3 сек | Стандартная речь |
| `happy` | 1.1x | 0.2 сек | Более быстрая, радостная |
| `sad` | 0.9x | 0.5 сек | Медленная, спокойная |
| `angry` | 1.15x | 0.15 сек | Быстрая, энергичная |

## 🎵 Примеры использования

### Python

```python
import requests

response = requests.post("http://localhost:8000/tts", json={
    "text": "Привет, это тест озвучки текста!",
    "voice": "eugene",
    "speed": 0.9
})

if response.status_code == 200:
    data = response.json()
    print(f"Файл готов: {data['file_url']}")

    # Скачиваем файл
    audio_response = requests.get(f"http://localhost:8000{data['file_url']}")
    with open("result.wav", "wb") as f:
        f.write(audio_response.content)
```

### JavaScript

```javascript
const response = await fetch('http://localhost:8000/tts', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    text: 'Привет, мир!',
    voice: 'xenia',
    speed: 1.1
  })
});

const data = await response.json();
console.log('Аудио готово:', data.file_url);
```

## ⚙️ Режимы замедления

### Обычное замедление (speed)
- `speed: 0.95` - Незначительное замедление
- `speed: 0.9` - Среднее замедление
- `speed: 0.8` - Сильное замедление

### Специальный режим (slow_down)
- `slow_down: true` - Автоматически устанавливает speed=0.93
- Добавляет паузы между абзацами
- Сохраняет естественные ударения

## 🔧 Технические детали

- **Модель:** Silero TTS v5.1
- **Язык:** Русский
- **Формат аудио:** WAV 48kHz, 16-bit
- **Максимальная длина текста:** 5000 символов
- **Автоматическая очистка:** Файлы старше 1 часа удаляются

## 📊 Мониторинг

### Список доступных голосов
```bash
curl http://localhost:8000/voices
```

### Очистка временных файлов
```bash
curl -X DELETE http://localhost:8000/cleanup
```

## 🐳 Docker запуск

```bash
# Сборка и запуск через Docker Compose
docker-compose up -d

# Или напрямую через Docker
docker build -t tts-api .
docker run -p 8000:8000 -v $(pwd)/temp_audio:/app/temp_audio tts-api
```

## 🚀 Продакшн запуск

```bash
# С помощью Gunicorn
pip install gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Или с помощью Docker
# Создайте Dockerfile и используйте многопроцессный режим
```

## 📝 Логирование

Сервис ведет логи в консоль. Для продакшена настройте логирование в файл:

```python
import logging
logging.basicConfig(filename='tts_api.log', level=logging.INFO)
```

## 📊 Мониторинг

### Проверка здоровья
```bash
curl http://localhost:8000/health
```

### Статистика использования
```bash
curl http://localhost:8000/stats
```

## 📝 Логирование

Сервис ведет логи в консоль. Для продакшена настройте логирование:

```python
import logging
logging.basicConfig(
    filename='tts_api.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 🚀 Продакшн рекомендации

### Переменные окружения
```bash
export TORCH_HOME=/models/torch  # Локальный кэш моделей
export HOST=0.0.0.0
export PORT=8000
```

### GPU оптимизация
- **Используйте CUDA 12.1+** для лучшей совместимости
- **Мониторьте память** через `/health` эндпоинт
- **Автоматическая очистка** предотвращает memory leaks
- **Semaphore** защищает от перегрузки

### Масштабирование
```bash
# Несколько инстансов за load balancer
docker run -p 8001:8000 tts-api
docker run -p 8002:8000 tts-api
```

### Мониторинг
- **Health checks** каждые 30 секунд
- **GPU memory monitoring** в реальном времени
- **Request latency tracking**
- **Automatic cleanup** старых файлов

## 🔒 Безопасность

- ✅ Валидация входных данных с Pydantic
- ✅ Ограничение длины текста по моделям
- ✅ Автоматическая очистка временных файлов (старше 1 часа)
- ✅ CORS поддержка для веб-приложений
- ✅ Асинхронная обработка запросов
- ✅ Кэширование моделей для производительности
- ✅ ThreadPoolExecutor для изоляции операций
- ✅ Semaphore для предотвращения перегрузки GPU
