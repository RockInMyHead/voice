#!/usr/bin/env python3
"""
Скрипт для запуска TTS API сервера
"""

import uvicorn
import os
import sys

def main():
    """Запуск сервера"""
    print("🚀 ЗАПУСК TTS API СЕРВЕРА")
    print("=" * 40)

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"

    print(f"📍 Хост: {host}")
    print(f"🔌 Порт: {port}")
    print(f"🔄 Автоперезагрузка: {'включена' if reload else 'выключена'}")
    print()
    print("📖 Документация API: http://localhost:8000/docs"    print("🎯 Корневой эндпоинт: http://localhost:8000"    print()
    print("🛑 Для остановки нажмите Ctrl+C")
    print()

    try:
        uvicorn.run(
            "app:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Сервер остановлен")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
