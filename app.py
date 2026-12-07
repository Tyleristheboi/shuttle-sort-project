import os
import gradio as gr
from sorter import merge_sort_stops

SAMPLE_DATA = """Stop A, 12, 3
Stop B, 4, 1
Stop C, 18, 5
Stop D, 7, 2
Stop E, 2, 0"""


def load_sample():
    """Reset the input textbox back to the default sample shuttle stops."""
    return SAMPLE_DATA


def run_simulation(raw_text):
    """Parse user input, run Merge Sort via sorter.py, and format UI outputs."""
    stops = []
    for line_num, line in enumerate(raw_text.strip().splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 3:
            return (
                f"**Input Error on line {line_num}:** Use `Stop Name, Wait Time, Queue Size`.",
                [],
                "",
            )
        stop_name = parts[0]
        try:
            wait_time = float(parts[1])
            crowd_count = int(parts[2])
        except ValueError:
            return (
                f"**Input Error on line {line_num}:** Wait time and crowd count must be numbers.",
                [],
                "",
            )
        stops.append(
            {
                "stop_name": stop_name,
                "wait_time": wait_time,
                "crowd_count": crowd_count,
            }
        )

    if not stops:
        return "**Input Error:** Please enter at least one shuttle stop.", [], ""

    # Run custom Merge Sort and capture step-by-step trace logs
    result = merge_sort_stops(stops)

    if isinstance(result, tuple):
        sorted_stops, trace = result
    else:
        sorted_stops = result
        trace = ["Merge sort completed."]

    best = sorted_stops[0]
    best_name = best.get("stop_name", best.get("name", "Unknown"))
    best_wait = best.get("wait_time", "N/A")
    best_crowd = best.get("crowd_count", best.get("queue_size", "N/A"))

    recommendation = (
        f"### Recommended Next Stop: **{best_name}**\n"
        f"- **Wait Time:** {best_wait} min\n"
        f"- **Crowd Count:** {best_crowd}"
    )

    ranked_rows = [
        [
            rank,
            s.get("stop_name", s.get("name", "Unknown")),
            s.get("wait_time", "N/A"),
            s.get("crowd_count", s.get("queue_size", "N/A")),
        ]
        for rank, s in enumerate(sorted_stops, start=1)
    ]

    if isinstance(trace, (list, tuple)):
        trace_text = "\n".join(str(step) for step in trace)
    else:
        trace_text = str(trace)

    return recommendation, ranked_rows, trace_text


with gr.Blocks(title="Shuttle Stop Priority Sorter") as demo:
    gr.Markdown("# Shuttle Stop Priority Sorter (Merge Sort)")
    gr.Markdown(
        "Enter one stop per line as `Stop Name, Wait Time (min), Crowd Count` to rank stops using Merge Sort."
    )

    input_box = gr.Textbox(
        label="Shuttle Stops Input",
        value=SAMPLE_DATA,
        lines=6,
    )

    with gr.Row():
        run_btn = gr.Button("Run Merge Sort Simulation", variant="primary")
        sample_btn = gr.Button("Load Sample Data")

    recommendation_out = gr.Markdown(label="Recommendation")
    table_out = gr.Dataframe(
        headers=["Rank", "Stop Name", "Wait Time (min)", "Crowd Count"],
        label="Ranked Shuttle Stops",
    )
    trace_out = gr.Textbox(label="Merge Sort Step-by-Step Trace", lines=10)

    run_btn.click(
        fn=run_simulation,
        inputs=input_box,
        outputs=[recommendation_out, table_out, trace_out],
    )
    sample_btn.click(fn=load_sample, outputs=input_box)

if __name__ == "__main__":
    # Render provides PORT via environment variable; default to 7860 for local runs
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)