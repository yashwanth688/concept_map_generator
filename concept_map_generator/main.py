"""
main.py
-------
CLI entrypoint for the Concept Map Generator.

Flow:
    Input Text -> Groq API Extraction -> Graph Visualization

Run with:
    python main.py
"""

import sys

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


def get_input_text() -> str:
    """
    Prompts the user to either use the default sample text or paste
    their own custom engineering text.
    """
    print("=" * 60)
    print("Concept Map Generator for Engineering Topics")
    print("=" * 60)
    print("\nChoose input mode:")
    print("  1. Use default sample text (Microcontrollers)")
    print("  2. Paste your own custom text")

    choice = input("\nEnter choice [1/2]: ").strip()

    if choice == "2":
        print("\nPaste your engineering text below.")
        print("When finished, enter an empty line and press Enter:\n")
        lines = []
        while True:
            try:
                line = input()
            except EOFError:
                break
            if line.strip() == "":
                break
            lines.append(line)

        custom_text = "\n".join(lines).strip()
        if not custom_text:
            print("\nNo text provided. Falling back to default sample text.")
            return DEFAULT_TEXT

        return custom_text

    return DEFAULT_TEXT


def main():
    text = get_input_text()

    print("\n[1/3] Sending text to Groq API for concept extraction...")
    try:
        extractor = GroqConceptExtractor()
        graph_data = extractor.extract_graph(text)
    except ValueError as e:
        print(f"\nError during concept extraction:\n{e}")
        sys.exit(1)

    print(f"[2/3] Extracted {len(graph_data.get('nodes', []))} nodes and "
          f"{len(graph_data.get('edges', []))} edges.")

    print("[3/3] Building and rendering concept map...")
    visualizer = ConceptMapVisualizer()
    visualizer.generate_map(graph_data, output_filename="concept_map.png")

    print("\nDone! Your concept map has been generated.")


if __name__ == "__main__":
    main()
