# Lab 04: Renode Otomatik HIL Emülasyonu ve Hata Enjeksiyonu CI

**İlgili Modül:** [Modül 4 — Yapay Zeka Destekli Gömülü Geliştirme ve HIL Doğrulama](../../modules/04-ai-assisted-dev-and-hil-verification/README.md)

## Amaç

Fiziksel geliştirme kartı olmadan **Renode** emülatörü ve **Robot Framework** kullanarak:
1. Derlenmiş bir firmware'i (`.elf`) deterministik sanal donanımda başlatmak,
2. UART üzerinden beklenen telemetri çıktısını doğrulamak,
3. Yapay zeka tarafından üretilen sensör sürücüleri için **hata enjeksiyonu (fault injection)** vektörleri üretmek (bozuk CRC, `0x00`/`0xFF` kilitli hat, kesik çerçeve).

## Dosyalar

* [sim/sensor_node.resc](sim/sensor_node.resc): Renode makine betiği (STM32F4Discovery şablonu).
* [tests/fault_injection.robot](tests/fault_injection.robot): Robot Framework otomatik test senaryosu.
* [scripts/generate_fuzz_vectors.py](scripts/generate_fuzz_vectors.py): CRC-8'li geçerli ve bozuk SPI/UART fuzz vektörleri üreten Python betiği (hemen çalıştırılabilir!).

## Kullanım

```bash
# 1. Fuzz vektörlerini üretin ve doğrulayın (Renode gerektirmez)
python labs/lab-04-renode-automated-hil-ci/scripts/generate_fuzz_vectors.py --count 1000 --seed 42

# 2. Renode ile Robot testini çalıştırın (firmware ELF yolu verilerek)
renode-test labs/lab-04-renode-automated-hil-ci/tests/fault_injection.robot
```
