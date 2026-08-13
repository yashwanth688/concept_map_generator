"""
app.py
------
Streamlit dashboard for the Concept Map Generator project.

Sections:
    1. Project Overview     - what the project does and how it works
    2. Subjects Used        - engineering subjects/topics the tool supports
    3. Live Demo (Main App) - the actual concept map generator
    4. Technologies Used    - tech stack behind the project

Run with:
    streamlit run app.py
"""

import io

import streamlit as st

from groq_client import GroqConceptExtractor
from graph_builder import ConceptMapVisualizer


DEFAULT_TEXT = """
Microcontrollers are compact integrated circuits designed to govern a
specific operation in an embedded system. A microcontroller typically
contains a CPU, RAM, ROM, and I/O peripherals on a single chip. The CPU
executes instructions stored in ROM, while RAM is used for temporary
data storage during program execution. Microcontrollers communicate
with external devices through I/O peripherals such as GPIO pins, UART,
SPI, and I2C interfaces. UART enables serial communication between the
microcontroller and other devices, while SPI and I2C are commonly used
for communicating with sensors and other peripheral chips. Interrupts
allow the CPU to respond immediately to external events without
continuously polling I/O peripherals. Timers are used to generate
precise delays and PWM signals, which are essential for controlling
motors and dimming LEDs. Microcontrollers are the foundation of
embedded systems, powering devices ranging from washing machines to
industrial automation controllers.
"""

SUBJECTS = [
    {
        "name": "Microcontrollers & Embedded Systems",
        "description": "CPU, RAM, ROM, GPIO, UART, SPI, I2C, interrupts, timers, PWM.",
    },
    {
        "name": "Data Structures",
        "description": "Arrays, linked lists, stacks, queues, trees, graphs, hash tables.",
    },
    {
        "name": "Computer Networks",
        "description": "OSI model, TCP/IP, routing, switching, protocols.",
    },
    {
        "name": "Digital Electronics",
        "description": "Logic gates, flip-flops, combinational & sequential circuits.",
    },
    {
        "name": "Control Systems",
        "description": "Feedback loops, transfer functions, stability, controllers.",
    },
    {
        "name": "Operating Systems",
        "description": "Processes, threads, scheduling, memory management, deadlocks.",
    },
]

TECHNOLOGIES = [
    {"name": "Python", "role": "Core programming language for the entire project."},
    {"name": "Streamlit", "role": "Interactive web dashboard and live demo UI."},
    {"name": "Groq API", "role": "LLM inference (llama-3.3-70b-versatile) for concept extraction."},
    {"name": "python-dotenv", "role": "Secure loading of the Groq API key from .env."},
    {"name": "NetworkX", "role": "Directed graph construction for concepts and relationships."},
    {"name": "Matplotlib", "role": "Rendering the concept map as a visual graph image."},
]


st.set_page_config(
    page_title="Concept Map Generator",
    page_icon="🧠",
    layout="wide",
)


def render_overview():
    st.header("📌 Project Overview")
    st.markdown(
        """
        **Concept Map Generator for Engineering Topics** turns a block of raw
        engineering text into a visual, directed **concept map** — a diagram
        that shows key concepts as nodes and the relationships between them
        as labeled, directed edges.

        **How it works:**
        1. **Input** — Paste any engineering text, or use the built-in sample.
        2. **Extraction** — The text is sent to the **Groq API**, which
           identifies concepts and relationships and returns them as
           structured JSON.
        3. **Visualization** — The extracted graph is rendered with
           **NetworkX** and **Matplotlib** as a labeled, directed concept map.

        This dashboard wraps the whole pipeline in an interactive Streamlit
        app so you can try it live, see what subjects it works well with,
        and review the technology stack behind it.
        """
    )


def render_subjects():
    st.header("📚 Subjects Used")
    st.markdown(
        "The concept extraction prompt is general-purpose, so it works "
        "well across a range of engineering subjects, including:"
    )
    cols = st.columns(2)
    for i, subject in enumerate(SUBJECTS):
        with cols[i % 2]:
            st.markdown(f"**{subject['name']}**")
            st.caption(subject["description"])
            st.write("")


def render_technologies():
    st.header("🛠️ Technologies Used")
    for tech in TECHNOLOGIES:
        col1, col2 = st.columns([1, 3])
        with col1:
            st.markdown(f"**{tech['name']}**")
        with col2:
            st.write(tech["role"])
    st.divider()
    st.caption("See `requirements.txt` for exact package dependencies.")


def render_live_demo():
    st.header("🚀 Live Demo — Concept Map Generator")
    st.markdown(
        "This is the main project. Paste your own engineering text below, "
        "or use the default sample, then generate a live concept map."
    )

    input_mode = st.radio(
        "Choose input mode",
        ["Use default sample text", "Paste your own text"],
        horizontal=True,
    )

    if input_mode == "Paste your own text":
        text = st.text_area("Engineering text", height=220, placeholder="Paste your text here...")
    else:
        text = DEFAULT_TEXT
        with st.expander("View default sample text"):
            st.write(text)

    generate = st.button("Generate Concept Map", type="primary")

    if generate:
        if not text or not text.strip():
            st.warning("Please provide some text before generating a concept map.")
            return

        with st.spinner("Extracting concepts via Groq API..."):
            try:
                extractor = GroqConceptExtractor()
                graph_data = extractor.extract_graph(text)
            except ValueError as e:
                st.error(f"Concept extraction failed:\n\n{e}")
                return

        st.success(
            f"Extracted {len(graph_data.get('nodes', []))} nodes and "
            f"{len(graph_data.get('edges', []))} edges."
        )

        with st.spinner("Rendering concept map..."):
            visualizer = ConceptMapVisualizer()
            try:
                fig = visualizer.build_figure(graph_data)
            except ValueError as e:
                st.error(f"Visualization failed:\n\n{e}")
                return

        st.pyplot(fig)

        # Offer a PNG download of the generated concept map
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
        buf.seek(0)
        st.download_button(
            label="Download concept_map.png",
            data=buf,
            file_name="concept_map.png",
            mime="image/png",
        )

        with st.expander("View raw extracted JSON"):
            st.json(graph_data)


def main():
    st.title("🧠 Concept Map Generator Dashboard")
    st.caption("Engineering topic concept maps, powered by Groq + NetworkX + Matplotlib")

    tab_overview, tab_subjects, tab_demo, tab_tech = st.tabs(
        ["Project Overview", "Subjects Used", "Live Demo (Main Project)", "Technologies Used"]
    )

    with tab_overview:
        render_overview()

    with tab_subjects:
        render_subjects()

    with tab_demo:
        render_live_demo()

    with tab_tech:
        render_technologies()


if __name__ == "__main__":
    main()
