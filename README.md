#AlterEgo Smart Glasses
An open-source,hands free smart glasses and HUB prototype built with a **seeed Xiao esp-32-S3**
microcontroller in c++,paried with a real time **livekit** voice and HUD text bridge for coding assistance,object identification,and audio control.

## Current build status
* **Optical Reflection & Display Flip (validated):** Confirmed 45° beam-splitter reflection geometry on a breadboard bench jig using a temporary clear plastic combiner and a `0.96"` I2C OLED displaying `ALTEREGO V1` status text[cite: 3, 5, 6]. Applied vertical scan inversion (`0xC0`) so the reflected HUD reads upright and left-to-right[cite: 6].
* **Voice & HUD Bridge Pipeline (completed):** Implemented a LiveKit `AgentServer` / `AgentSession` bridge (`silero` VAD, `deepgram` STT, Groq-backed LLM via `AsyncOpenAI`, `cartesia` TTS via LiveKit inference, and `ai_coustics` noise enhancement) that invokes the core `compiled` graph in `main.py`, speaks short ASCII responses, and publishes HUD strings to the `"hud_text"` topic.
* **Next Hardware Milestones:**
  * Calibrate convex lens focal distance and OLED-to-lens spacing on the bench jig.
  * Upgrade from temporary clear plastic to a thin `50/50` beam-splitter plate or single-surface `50%` reflective film on thin glass/acrylic to reduce double-image ghosting[cite: 2, 6].
  * Integrate IMU gesture triggers, salvaged earpiece speaker audio, and camera-based object identification.
  * Transition from breadboard jig to a lightweight wearable frame/enclosure.

## Hardware Stack and Bill of matrials(BOM)
| subsystem | component|
| **compute** | seeed Xiao esp-32-S3|
| **micro-display** | `0.96"` I2C OLED(later planned to replace it with 0.49 inch Micro OLED Display 1920X1080) |
| **combiner optics** | clear plastic plate(later `50/50` beam splitter / film upgrade) |
| **audio** | normal speaker(later planned to switch Salvaged earpiece speaker) |
| **vision** |  camera module(tested/worked) |
| **motion** | IMU sensor(planned) |
| **frame** | 3-d printed if possible or normal frame later on |

# Repo structured
## Repository File Guide

| File | Role |
| `hardware_code.ino` | XIAO ESP32-S3 C++ / Arduino firmware for hardware I/O, audio processing, and connection handling |
| `voice.py` | LiveKit real-time voice agent (`Assistant`), turn handling, `"hud_text"` data publishing, and `main.py` invocation |
| `connection.py` | Connection handling and audio/transport utilities |
| `main.py` | Entry point exposing the `compiled` state graph invoked by `voice.py` |
| `orchestrator.py` | Coordinates multi-step assistant execution and state updates |
| `router.py` | Routes requests/states across graph nodes and tools |
| `schema.py` | Shared state and data schemas across the graph pipeline |
| `model.py` | Model/orchestrator configuration and helper structures |
| `custom_def.py` | Custom definitions and helper logic supporting graph nodes |
| `code_checker.py` | Validates/checks generated or submitted code before execution |
| `executor_node.py` | Graph node responsible for executing code/tasks |
| `sandbox.py` | Isolated execution environment for running code safely |
| `tts_function.py` | Text-to-speech helper functions |
| `Dockerfile` | Container definition including sandboxed code execution support |
| `requirements.txt` | Python dependencies for the assistant and execution backend |

# Decleration for AI
**connection.py** and **hardware_code** is coded with AI.But the whole AI coding ratio is still less than 20 to 25%
