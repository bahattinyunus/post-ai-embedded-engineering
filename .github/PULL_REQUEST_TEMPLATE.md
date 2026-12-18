## Özet

<!-- Bu PR'da ne değiştirildi ve neden gerekli? -->

## `AGENTS.md` Doğrulama Kanıt Tablosu

| Kriter | Hedef / Sınır | Ölçülen Değer | Durum |
| :--- | :--- | :--- | :--- |
| **Flash Ayak İzi (`.text` + `.rodata`)** | Modül bütçesi dahilinde | `... bytes` | `[ ]` |
| **Statik SRAM (`.data` + `.bss`)** | Modül bütçesi dahilinde | `... bytes` | `[ ]` |
| **En Kötü Durum Çalışma Süresi (WCET)** | Ör. `< 15 ms` | `... ms / cycles` | `[ ]` |
| **Dinamik Bellek Kullanımı** | `0 byte` (Modül 1–5 & Capstone) | `0 byte` | `[ ]` |
| **Otomatik Doğrulama (`check_invariants.py` / `unittest` / CI)** | Tüm testler geçmeli | `... / ...` | `[ ]` |

## Kontrol Listesi

- [ ] `python tools/check_invariants.py` hatasız geçti.
- [ ] `python -m unittest discover -s tests -v` hatasız geçti.
- [ ] Modül 1–5 & Capstone MCU kodunda dinamik bellek tahsisi (`malloc`, `new`, `alloc`) yok.
- [ ] Derlenemeyen/çalıştırılamayan hedef araç zincirleri (ör. `arm-none-eabi-gcc`, Zephyr, Renode) açıklamada açıkça belirtildi.
