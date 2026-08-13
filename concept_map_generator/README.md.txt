# Concept Map Generator for Engineering Topics

A modular Python project that turns raw engineering text into a visual,
directed **concept map**. It uses the **Groq API** (LLM: `llama-3.3-70b-versatile`)
to extract key concepts (nodes) and their relationships (directed edges) from
a passage of text, then renders the result as a labeled graph image using
**NetworkX** and **Matplotlib**. The project also includes a **Streamlit
dashboard** (`app.py`) with an interactive live demo.

## Project Structure

```text
concept_map_generator/
│
├── .env                  # API Keys (Groq API Key stored securely here)
├── requirements.txt      # Project dependencies
├── README.md             # This file
├── app.py                # Streamlit dashboard (Overview, Subjects, Live Demo, Tech Stack)
├── groq_client.py        # Handles Groq LLM API calls & prompt logic
├── graph_builder.py      # Constructs NetworkX graphs & Matplotlib plots
└── main.py               # CLI entrypoint (alternative to the dashboard)
```

## How It Works

1. **Input** — You provide (or use the built-in default) a block of
   engineering text.
2. **Extraction** — `groq_client.py` sends the text to the Groq API and asks
   the model to return a strict JSON object describing concepts (`nodes`)
   and relationships (`edges`).
3. **Visualization** — `graph_builder.py` builds a directed graph from that
   JSON with NetworkX and renders it with Matplotlib.

You can run this either as a **CLI script** (`main.py`, saves a PNG file) or
as an **interactive Streamlit dashboard** (`app.py`).

## Streamlit Dashboard (`app.py`)

The dashboard is organized into four tabs:

| Tab | What it shows |
|---|---|
| **Project Overview** | What the project does and how the pipeline works |
| **Subjects Used** | Engineering subjects/topics the tool works well with (Microcontrollers, Data Structures, Networks, etc.) |
| **Live Demo (Main Project)** | The actual concept map generator — paste text, generate, view, and download the concept map |
| **Technologies Used** | The full tech stack behind the project |

## Setup Instructions

### 1. Navigate to the project directory

```bash
cd concept_map_generator
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Open the `.env` file and replace the placeholder with your actual Groq API
key (get one at [console.groq.com/keys](https://console.groq.com/keys)):

```ini
GROQ_API_KEY="gsk_your_actual_groq_key_here"
```

### 5. Run the application

**Option A — Streamlit dashboard (recommended):**

```bash
streamlit run app.py
```

This opens the interactive dashboard in your browser with the Project
Overview, Subjects Used, Live Demo, and Technologies Used tabs.

**Option B — Command-line script:**

```bash
python main.py
```

You'll be prompted to either use the built-in default sample text (about
microcontrollers) or paste your own custom engineering text. The generated
concept map will be saved as `concept_map.png` in the project root and
displayed on screen.

## Requirements

- Python 3.9+
- A valid Groq API key
- Dependencies listed in `requirements.txt`:
  - `groq`
  - `python-dotenv`
  - `networkx`
  - `matplotlib`
  - `streamlit`

## Notes

- The extraction prompt instructs the model to return **strict JSON only**
  (no markdown fences or commentary), and `groq_client.py` also strips any
  stray backtick code fences defensively before parsing.
- If the model returns malformed JSON, `extract_graph()` raises a clear
  `ValueError` with the raw response included for debugging.
- Node sizes in the rendered graph scale slightly with each node's degree
  (i.e., how many connections it has), making hub concepts visually stand
  out.
- `graph_builder.py` exposes `build_figure()`, which returns a Matplotlib
  figure directly — used by both the Streamlit live demo and the CLI's
  `generate_map()` (which additionally saves the figure to a PNG file).
