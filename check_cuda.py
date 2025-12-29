#!/usr/bin/env python3
"""
Проверка CUDA и PyTorch установки
"""

import torch
import sys

def check_cuda():
    """Проверка CUDA"""
    print("🔍 Проверка CUDA и PyTorch")
    print("=" * 40)

    # PyTorch версия
    print(f"PyTorch version: {torch.__version__}")

    # CUDA доступна
    cuda_available = torch.cuda.is_available()
    print(f"CUDA available: {cuda_available}")

    if cuda_available:
        # Информация о GPU
        device_count = torch.cuda.device_count()
        print(f"CUDA devices: {device_count}")

        for i in range(device_count):
            props = torch.cuda.get_device_properties(i)
            print(f"GPU {i}: {props.name}")
            print(f"  Memory: {props.total_memory // 1024**3} GB")
            print(f"  CUDA capability: {props.major}.{props.minor}")

        # Текущий device
        current_device = torch.cuda.current_device()
        print(f"Current CUDA device: {current_device}")

        # Тест CUDA тензора
        try:
            x = torch.randn(3, 3).cuda()
            print("✅ CUDA tensor creation: SUCCESS")
            print(f"   Tensor device: {x.device}")
        except Exception as e:
            print(f"❌ CUDA tensor creation: FAILED ({e})")
    else:
        print("❌ CUDA не доступна")
        print("💡 Рекомендации:")
        print("   1. Проверьте установку драйверов NVIDIA")
        print("   2. Установите PyTorch с CUDA:")
        print("      pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
        print("   3. Или используйте CPU версию (работает, но медленнее)")

    # MPS (для Mac M1/M2)
    if hasattr(torch, 'mps') and torch.mps.is_available():
        print("🍎 MPS available: Да (Apple Silicon)")
    else:
        print("🍎 MPS available: Нет")

    print("\n✅ Проверка завершена!")

if __name__ == "__main__":
    check_cuda()
