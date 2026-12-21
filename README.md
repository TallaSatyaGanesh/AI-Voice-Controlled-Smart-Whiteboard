# AI Voice Controlled Smart Whiteboard

A complete, high-performance, modular Python-based AI application that listens to the user's voice through the microphone (using **Whisper Speech-to-Text**) and dynamically renders real-time educational notes, geometric shapes, procedural vector object graphics, and canvas board controls on a digital whiteboard.

-----



## 🌟 Key Features

1. **Speech-to-Text (OpenAI Whisper & Fallback)**
   - Continuous audio streaming & Voice Activity Detection (VAD).
   - High-accuracy speech recognition using Whisper AI models (`base`, `tiny`, `small`).
   - Integrated SpeechRecognition fallback for seamless operation across all environments.

2. **Intelligent Command Routing Engine (`nlp/intent_classifier.py`)**
   - Automatically determines whether spoken input is:
     - 📝 **Normal Text Mode**: Educational definitions, sentences, lecture notes (e.g. *"Bioinformatics is an interdisciplinary scientific field..."*) -> Auto-formats into sleek cards on canvas.
     - 📐 **Drawing Commands (Shapes)**: *"Draw a square"*, *"Draw a rectangle"*, *"Draw a circle"*, *"Draw a triangle"*, *"Draw a line"*, *"Draw an arrow"*, *"Draw a star"*.
     - 🎨 **Object Commands**: *"Draw a laptop"*, *"Draw a phone"*, *"Draw a computer"*, *"Draw a house"*, *"Draw a tree"*, *"Draw a car"*, *"Draw a person"*, *"Draw a book"*.
     - ⚙️ **Board Control Commands**: *"Clear board"*, *"Undo"*, *"Redo"*, *"Save board"*, *"New page"*, *"Zoom in"*, *"Zoom out"*.

3. **Crisp Vector Object Rendering (`graphics/object_renderers.py`)**
   - High-resolution vector paths for objects (laptops, phones, houses, trees, cars, books, etc.) using PyQt6 `QPainter`.
   - Scale-independent crisp rendering without reliance on external image assets.

4. **Smart Auto-Layout Engine (`graphics/layout_engine.py`)**
   - Calculates collision bounding boxes in real-time.
   - Automatically places incoming text blocks and drawings without overlapping existing elements.

5. **Multi-Page & Command Stack History (`core/`)**
   - Complete **Undo / Redo** command pattern support.
   - Multi-page whiteboard tabs (*Page 1*, *Page 2*, etc.).
   - Board export to PNG / JPEG formats.

6. **Interactive Modern UI & Voice Simulator (`ui/`)**
   - Infinite canvas with smooth panning, zooming, and modern dot grid background.
   - Microphone status pill & audio level wave meter.
   - Live Speech & AI Command Drawer Log.
   - Built-in **Voice Command Simulation Bar** for quick typing/testing without a microphone.

-----

## 📁 Project Structure

```
AI Voice Controlled Smart Whiteboard/
├── main.py                     # Entry point & app bootstrap
├── requirements.txt            # Project dependencies
├── README.md                   # Complete documentation & instructions
├── audio/                      # Speech & Microphone Module
│   ├── __init__.py
│   ├── mic_stream.py           # Real-time microphone listener & VAD
│   └── whisper_stt.py          # OpenAI Whisper STT worker thread
├── nlp/                        # Intent & Command Router
│   ├── __init__.py
│   ├── intent_classifier.py    # Classifies speech into TEXT, SHAPE, OBJECT, CONTROL
│   └── command_parser.py       # Extracts color, scale, and styling parameters
├── graphics/                   # Canvas & Drawing Elements
│   ├── __init__.py
│   ├── canvas_view.py          # Interactive QGraphicsView (Pan, Zoom, Grid)
│   ├── graphics_items.py       # Text cards, Shapes, Vector Objects
│   ├── object_renderers.py     # QPainter vector renderers (Laptop, House, Tree, etc.)
│   └── layout_engine.py        # Collision detection & auto-layout engine
├── core/                       # State & History Management
│   ├── __init__.py
│   ├── board_manager.py        # Canvas state, pages, item insertion & image export
│   └── history_manager.py      # Undo / Redo Command Stack
└── ui/                         # User Interface Components
    ├── __init__.py
    ├── main_window.py          # Main PyQt6 Application Frame
    ├── toolbar.py              # Manual controls & quick shape/object toolbar
    ├── transcript_panel.py     # Live speech transcript & command log side panel
    └── style_sheets.py         # Modern QSS design tokens & theme styling
```

---

## 🛠️ Requirements & Installation

### Prerequisites
- **Python 3.8+** (Python 3.10 / 3.11 / 3.12 / 3.14 supported)
- Standard sound output & microphone input (optional; Voice Command Simulator included).

### Installation Steps

1. **Clone or open project directory**:
   ```bash
   cd "AI Voice Controlled Smart Whiteboard"
   ```

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   *Note: If `PyAudio` installation requires PortAudio on Linux/macOS or C++ build tools on Windows, `sounddevice` or `SpeechRecognition` will automatically serve as live audio drivers.*

---

## 🚀 How to Run

Launch the application via python:

```bash
python main.py
```

---

## 🧪 Sample Test Commands

You can speak these phrases into your microphone or type them directly into the **Voice Command Simulation Bar** at the bottom of the app:

### 1. Educational / Normal Text Mode
- `"Bioinformatics is an interdisciplinary scientific field that combines biology, computer science, mathematics, and statistics."`
- `"Artificial Intelligence enables computers to learn from data and make decisions."`

### 2. Drawing Commands (Shapes)
- `"Draw a square"`
- `"Draw a rectangle"`
- `"Draw a circle"`
- `"Draw a triangle"`
- `"Draw a line"`
- `"Draw an arrow"`
- `"Draw a star"`

### 3. Object Commands (Vector Graphics)
- `"Draw a laptop"`
- `"Draw a phone"`
- `"Draw a computer"`
- `"Draw a house"`
- `"Draw a tree"`
- `"Draw a car"`
- `"Draw a person"`
- `"Draw a book"`

### 4. Board Control Commands
- `"Clear board"`
- `"Undo"`
- `"Redo"`
- `"Save board"`
- `"New page"`
- `"Zoom in"`
- `"Zoom out"`

---

## 🏗️ Architecture Explanation

1. **Audio Layer (`audio/`)**: Captures real-time PCM audio chunks from microphone input without blocking the UI main thread using `PyQt6.QtCore.QThread`. Runs continuous transcription via Whisper.
2. **NLP Engine (`nlp/`)**: Takes raw text strings from STT, applies pattern matching and keyword extraction, and outputs a structured Intent Dictionary specifying category (`SHAPE`, `OBJECT`, `CONTROL`, `TEXT`) and payload.
3. **Smart Canvas & Vector Graphics (`graphics/`)**:
   - `QGraphicsScene` handles scene items.
   - `ObjectRenderer` procedural paths render laptops, houses, cars, and trees with custom `QPainter` geometry.
   - `SmartLayoutEngine` calculates non-intersecting grid coordinates for seamless auto-placement.
4. **History & State Layer (`core/`)**: Maintains Page states and an Undo/Redo stack following the Command Pattern.
5. **UI Layer (`ui/`)**: Displays the main application window with glassmorphic toolbar, side drawer transcript feed, microphone wave visualizer, and simulation bar.
