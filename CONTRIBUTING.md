# Katkı Rehberi (CONTRIBUTING)

Bu depoya yapılan tüm katkılar (insan mühendisler ve otonom kodlama ajanları) [AGENTS.md](AGENTS.md) içindeki deterministik gömülü mühendislik kurallarına tabidir.

## Hızlı Doğrulama Komutları

PR açmadan önce aşağıdaki kontrolleri yerelde çalıştırın:

```bash
# 1. Dinamik bellek yasağı, HAL izolasyonu, DMA hizalama ve Markdown bağlantı kontrolü
python tools/check_invariants.py

# 2. Tüm Python simülatör ve analizör birim testleri
python -m unittest discover -s tests -v

# 3. (İsteğe bağlı — GCC/G++/Rust kuruluysa) C11/C++20/Rust host testleri
gcc -std=c11 -Wall -Wextra -Werror -Wconversion -Wshadow -Ilabs/capstone-aegis-edge-node/src \
  labs/capstone-aegis-edge-node/src/safety_shield.c \
  labs/capstone-aegis-edge-node/tests/test_safety_shield.c -o /tmp/test_aegis -lm && /tmp/test_aegis
```

## Altın Kurallar

1. **Sıfır Dinamik Bellek:** Modül 1–5 ve Capstone MCU kodlarında çalışma zamanında heap tahsisi (`malloc`, `calloc`, `realloc`, `free`, `new`, `delete`, Rust `alloc`) yasaktır.
2. **Donanım İzolasyonu:** Algoritma çekirdekleri doğrudan üretici HAL başlıklarını (`stm32*_hal.h` vb.) dahil edemez.
3. **Doğrulama Şeffaflığı:** Yerelde derleyemediğiniz veya emüle edemediğiniz kodları "doğrulandı" olarak işaretlemeyin; eksik araç zincirlerini PR açıklamasında belirtin.
