# can-enc — Robust Anti-Theft System for Vehicles to Counteract CAN Attacks

Degree final-year project. Authenticated group key exchange over CAN/J1939.

## Layout

| Folder | Contents |
|--------|----------|
| `project/` | The real project |
| `project/deliverable/` | Final code: Data Link Layer (ESP32-IDF j1939: KLE/IMM/CLM/sniff), Application Layer (KLE/CLM/IMM), Tests |
| `project/matlab/` | MATLAB analysis |
| `project/newhope/` | NewHope lattice key-exchange reference |
| `project/stm32 libs/` | STM32 support libraries |
| `submissions/` | University submissions — presentations, interim/final reports, poster, slides, drawings |
| `archive/` | Trial-and-error / dev history (nothing lost) |
| `archive/python-trials/` | bd*.py, group_bd*.py, test_*.py iterations |
| `archive/app-layer-dev/` | application/, bd-exchange/ dev versions |
| `archive/transport-dev/` | transport Protocol/ dev tree (ISO-TP, J1939, CAN tests) |

## Build artifacts

`build/`, `managed_components/`, `.pio/`, `venv/` are gitignored and regenerable
(`idf.py build`, `pio run`, `uv venv`). Deleted in cleanup (was 7.5G → 380M).
