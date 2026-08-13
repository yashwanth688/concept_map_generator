"""
graph_builder.py
-----------------
Builds and visualizes a directed concept graph using NetworkX for
graph construction and Matplotlib for rendering. Can save the concept
map to an image file (CLI use) or return a Matplotlib figure object
directly (Streamlit dashboard use).
"""

import networkx as nx
import matplotlib.pyplot as plt


class ConceptMapVisualizer:
    """
    Converts extracted concept graph data (nodes + edges) into a
    visual, directed concept map.
    """

    def __init__(self, figsize=(14, 10), seed: int = 42):
        self.figsize = figsize
        self.seed = seed

    def build_figure(self, data: dict):
        """
        Builds a directed graph from the given data and renders it as
        a labeled concept map, returning the Matplotlib Figure object
        (does not save or display it).

        Args:
            data (dict): {
                "nodes": [str, ...],
                "edges": [{"source": str, "target": str, "label": str}, ...]
            }

        Returns:
            matplotlib.figure.Figure: The rendered concept map figure.
        """

        nodes = data.get("nodes", [])
        edges = data.get("edges", [])

        if not nodes:
            raise ValueError("No nodes found in the provided data. Cannot build a graph.")

        # --- Build the directed graph ---
        graph = nx.DiGraph()
        graph.add_nodes_from(nodes)

        edge_labels = {}
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            label = edge.get("label", "")

            if source is None or target is None:
                continue

            # Ensure both endpoints exist as nodes even if the model
            # forgot to declare them explicitly.
            if source not in graph:
                graph.add_node(source)
            if target not in graph:
                graph.add_node(target)

            graph.add_edge(source, target, label=label)
            edge_labels[(source, target)] = label

        # --- Layout ---
        pos = nx.spring_layout(graph, seed=self.seed, k=0.9)

        # --- Plot ---
        fig, ax = plt.subplots(figsize=self.figsize)

        node_sizes = [2200 + 250 * graph.degree(n) for n in graph.nodes()]

        nx.draw_networkx_nodes(
            graph,
            pos,
            node_color="#7fb3ff",
            edgecolors="#1f4e8c",
            linewidths=2.0,
            node_size=node_sizes,
            ax=ax,
        )

        nx.draw_networkx_edges(
            graph,
            pos,
            arrowstyle="-|>",
            arrowsize=20,
            edge_color="#555555",
            width=1.6,
            connectionstyle="arc3,rad=0.08",
            ax=ax,
        )

        nx.draw_networkx_labels(
            graph,
            pos,
            font_size=10,
            font_weight="bold",
            font_color="#0a1f3d",
            ax=ax,
        )

        nx.draw_networkx_edge_labels(
            graph,
            pos,
            edge_labels=edge_labels,
            font_size=8,
            font_color="#333333",
            label_pos=0.5,
            ax=ax,
        )

        ax.set_title("Concept Map", fontsize=16, fontweight="bold")
        ax.axis("off")
        fig.tight_layout()

        return fig

    def generate_map(self, data: dict, output_filename: str = "concept_map.png"):
        """
        Builds the concept map figure, saves it to `output_filename`,
        and displays it on screen. Used by the CLI entrypoint
        (main.py).

        Args:
            data (dict): Extracted concept graph data (nodes + edges).
            output_filename (str): Path to save the rendered PNG image.
        """
        fig = self.build_figure(data)
        fig.savefig(output_filename, dpi=200, bbox_inches="tight")
        print(f"Concept map saved to: {output_filename}")
        plt.show()
