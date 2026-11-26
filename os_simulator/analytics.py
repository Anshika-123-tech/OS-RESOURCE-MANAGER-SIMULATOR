
import csv
import json
from pathlib import Path
from datetime import datetime
from html import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from os_simulator.scheduling import (
    fcfs,
    sjf,
    round_robin,
    priority_scheduling
)
from os_simulator.memory import compare_memory_strategies
from os_simulator.deadlock import banker_safety
from os_simulator.disk import compare_disk_algorithms


# ---------------------------------------------------------
# CPU ANALYSIS
# ---------------------------------------------------------

def calculate_cpu_metrics(processes, results):
    """Calculate performance metrics for a CPU scheduling algorithm."""

    if not processes or not results:
        raise ValueError("CPU processes and results cannot be empty.")

    total_processes = len(processes)

    # Map each process ID to its original arrival time.
    arrival_times = {
        process["pid"]: process["arrival"]
        for process in processes
    }

    total_burst = sum(
        process["burst"] for process in processes
    )

    makespan = max(
        process["completion"] for process in results
    )

    average_waiting = sum(
        process["waiting"] for process in results
    ) / total_processes

    average_turnaround = sum(
        process["turnaround"] for process in results
    ) / total_processes

    # Response time = first execution time - arrival time.
    average_response = sum(
        process["start"] - arrival_times[process["pid"]]
        for process in results
    ) / total_processes

    cpu_utilization = (
        total_burst / makespan * 100 if makespan > 0 else 0
    )

    throughput = (
        total_processes / makespan if makespan > 0 else 0
    )

    return {
        "average_waiting_time": round(average_waiting, 2),
        "average_turnaround_time": round(average_turnaround, 2),
        "average_response_time": round(average_response, 2),
        "cpu_utilization": round(cpu_utilization, 2),
        "throughput": round(throughput, 3),
        "makespan": makespan,
        "total_burst_time": total_burst,
        "processes": results
    }


# ---------------------------------------------------------
# COMPLETE SYSTEM ANALYSIS
# ---------------------------------------------------------

def run_cpu_comparison(processes, quantum=2):
    """Run and compare all CPU scheduling algorithms."""

    if not processes:
        raise ValueError("At least one CPU process is required.")

    if quantum <= 0:
        raise ValueError("Time quantum must be greater than zero.")

    algorithms = {
        "FCFS": fcfs(processes),
        "SJF": sjf(processes),
        "Priority": priority_scheduling(processes),
        "Round Robin": round_robin(
            processes, quantum=quantum
        )["results"]
    }

    comparison = {}

    for name, results in algorithms.items():
        comparison[name] = calculate_cpu_metrics(
            processes, results
        )

    return comparison


def get_cpu_winners(cpu):
    """Identify algorithms with the lowest waiting and turnaround times."""

    if not cpu:
        raise ValueError("CPU comparison results cannot be empty.")

    return {
        "best_waiting_time": min(
            cpu,
            key=lambda name: cpu[name]["average_waiting_time"]
        ),
        "best_turnaround_time": min(
            cpu,
            key=lambda name: cpu[name]["average_turnaround_time"]
        ),
        "best_response_time": min(
            cpu,
            key=lambda name: cpu[name]["average_response_time"]
        )
    }

def run_analysis(dataset):
    """Run all simulation modules and combine their results."""

    required = ["processes", "memory", "banker", "disk"]

    for key in required:
        if key not in dataset:
            raise ValueError(f"Missing dataset section: {key}")

    processes = dataset["processes"]

    if not processes:
        raise ValueError("The process dataset is empty.")

    # CPU scheduling analysis
    cpu_summary = run_cpu_comparison(processes, quantum=2)
    cpu_winners = get_cpu_winners(cpu_summary)

    # Memory allocation analysis
    memory = dataset["memory"]

    memory_results = compare_memory_strategies(
        memory["blocks"],
        memory["processes"]
    )

    # Deadlock avoidance analysis
    banker = dataset["banker"]

    deadlock_result = banker_safety(
        banker["available"],
        banker["allocation"],
        banker["maximum"]
    )

    # Disk scheduling analysis
    disk = dataset["disk"]

    disk_results = compare_disk_algorithms(
        disk["requests"],
        disk["head"],
        disk["disk_size"]
    )

    return {
        "generated_at": datetime.now().astimezone().isoformat(),
        "cpu": cpu_summary,
        "cpu_winners": cpu_winners,
        "memory": memory_results,
        "deadlock": deadlock_result,
        "disk": disk_results
    }

# ---------------------------------------------------------
# JSON EXPORT
# ---------------------------------------------------------

def export_json(report, output_dir):
    """Export complete simulation results as JSON."""

    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    file_path = path / "simulation_report.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return file_path


# ---------------------------------------------------------
# CSV EXPORT
# ---------------------------------------------------------

def export_csv(report, output_dir):
    """Export CPU, memory and disk comparisons as CSV."""

    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    file_path = path / "algorithm_comparison.csv"

    rows = []

    # CPU metrics
    for name, result in report["cpu"].items():

        metrics = [
            ("Average Waiting Time", result["average_waiting_time"]),
            ("Average Turnaround Time", result["average_turnaround_time"]),
            ("Average Response Time", result["average_response_time"]),
            ("CPU Utilization (%)", result["cpu_utilization"]),
            ("Throughput", result["throughput"]),
            ("Makespan", result["makespan"])
        ]

        for metric, value in metrics:
            rows.append({
                "module": "CPU Scheduling",
                "algorithm": name,
                "metric": metric,
                "value": value
            })

    # Memory metrics
    for name, result in report["memory"].items():
        rows.append({
            "module": "Memory Management",
            "algorithm": name,
            "metric": "Memory Utilization (%)",
            "value": result["utilization_percent"]
        })

    # Disk metrics
    for name, result in report["disk"].items():
        rows.append({
            "module": "Disk Scheduling",
            "algorithm": name,
            "metric": "Total Head Movement",
            "value": result["total_head_movement"]
        })

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["module", "algorithm", "metric", "value"]
        )

        writer.writeheader()
        writer.writerows(rows)

    return file_path


# ---------------------------------------------------------
# CHART HELPERS
# ---------------------------------------------------------

def save_comparison_chart(names, values, title, xlabel, ylabel,
                          file_path, lower_is_better=True):
    """Create a labelled pastel comparison bar chart."""

    colors = [
        "#78A9E8",
        "#CE63CF",
        "#A183D9",
        "#EF789F"
    ]

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("#FFF7F7")
    ax.set_facecolor("#FFF7F7")

    bars = ax.bar(
        names,
        values,
        color=[colors[i % len(colors)] for i in range(len(names))],
        width=0.58,
        edgecolor="white",
        linewidth=1.5
    )

    ax.set_title(
        title,
        fontsize=14,
        fontweight="bold",
        color="#28253B",
        pad=18
    )

    ax.set_xlabel(xlabel, color="#777386")
    ax.set_ylabel(ylabel, color="#777386")

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.25
    )

    ax.set_axisbelow(True)

    for bar, value in zip(bars, values):
        ax.annotate(
            str(value),
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            fontsize=9,
            fontweight="bold",
            color="#28253B"
        )

    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.tick_params(axis="both", length=0, colors="#777386")
    fig.tight_layout()

    plt.savefig(file_path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)

    return file_path


# ---------------------------------------------------------
# CHART EXPORT
# ---------------------------------------------------------

def export_charts(report, output_dir):
    """Generate CPU, memory and disk comparison charts."""

    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    generated = []
    cpu = report["cpu"]

    names = list(cpu.keys())

    # CPU waiting time
    generated.append(save_comparison_chart(
        names,
        [v["average_waiting_time"] for v in cpu.values()],
        "CPU Scheduling - Average Waiting Time",
        "Scheduling Algorithm",
        "Waiting Time",
        path / "cpu_waiting_time.png"
    ))

    # CPU turnaround time
    generated.append(save_comparison_chart(
        names,
        [v["average_turnaround_time"] for v in cpu.values()],
        "CPU Scheduling - Average Turnaround Time",
        "Scheduling Algorithm",
        "Turnaround Time",
        path / "cpu_turnaround_time.png"
    ))

    # CPU response time
    generated.append(save_comparison_chart(
        names,
        [v["average_response_time"] for v in cpu.values()],
        "CPU Scheduling - Average Response Time",
        "Scheduling Algorithm",
        "Response Time",
        path / "cpu_response_time.png"
    ))

    # CPU utilization
    generated.append(save_comparison_chart(
        names,
        [v["cpu_utilization"] for v in cpu.values()],
        "CPU Scheduling - CPU Utilization",
        "Scheduling Algorithm",
        "Utilization (%)",
        path / "cpu_utilization.png",
        lower_is_better=False
    ))

    # Memory utilization
    memory = report["memory"]

    generated.append(save_comparison_chart(
        list(memory.keys()),
        [v["utilization_percent"] for v in memory.values()],
        "Memory Allocation - Utilization",
        "Allocation Strategy",
        "Utilization (%)",
        path / "memory_utilization.png",
        lower_is_better=False
    ))

    # Disk head movement
    disk = report["disk"]

    generated.append(save_comparison_chart(
        list(disk.keys()),
        [v["total_head_movement"] for v in disk.values()],
        "Disk Scheduling - Total Head Movement",
        "Scheduling Algorithm",
        "Head Movement",
        path / "disk_head_movement.png"
    ))

    return generated


# ---------------------------------------------------------
# HTML REPORT
# ---------------------------------------------------------

def export_html(report, output_dir):
    """Create a readable HTML summary report."""

    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    cpu_rows = ""

    for name, data in report["cpu"].items():
        cpu_rows += (
            f"<tr><td>{escape(name)}</td>"
            f"<td>{data['average_waiting_time']}</td>"
            f"<td>{data['average_turnaround_time']}</td>"
            f"<td>{data['average_response_time']}</td>"
            f"<td>{data['cpu_utilization']}%</td>"
            f"<td>{data['throughput']}</td>"
            f"<td>{data['makespan']}</td></tr>"
        )

    memory_rows = "".join(
        f"<tr><td>{escape(name)}</td>"
        f"<td>{data['utilization_percent']}%</td>"
        f"<td>{sum(a['status'] == 'Allocated' for a in data['allocations'])}</td>"
        f"</tr>"
        for name, data in report["memory"].items()
    )

    disk_rows = "".join(
        f"<tr><td>{escape(name)}</td>"
        f"<td>{data['total_head_movement']}</td></tr>"
        for name, data in report["disk"].items()
    )

    winners = report["cpu_winners"]
    status = escape(str(report["deadlock"]["status"]))
    sequence = " → ".join(
        escape(str(item))
        for item in report["deadlock"]["safe_sequence"]
    )

    chart_files = [
        "cpu_waiting_time.png",
        "cpu_turnaround_time.png",
        "cpu_response_time.png",
        "cpu_utilization.png",
        "memory_utilization.png",
        "disk_head_movement.png"
    ]

    chart_html = "".join(
        f'<img src="{filename}" alt="{filename}">'
        for filename in chart_files
    )

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>OS Resource Manager Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 35px;
                background: #fff7f7;
                color: #28253b;
            }}
            h1, h2 {{ color: #5543a5; }}
            table {{
                border-collapse: collapse;
                width: 100%;
                background: white;
                margin-bottom: 25px;
            }}
            th, td {{
                border: 1px solid #e4dfea;
                padding: 11px;
                text-align: left;
            }}
            th {{ background: #e9e3fa; }}
            .status {{
                padding: 15px;
                background: #e0f2e9;
                border-radius: 7px;
            }}
            .winner {{
                padding: 15px;
                background: white;
                border-left: 5px solid #a183d9;
                margin-bottom: 12px;
            }}
            img {{
                max-width: 100%;
                display: block;
                margin: 18px auto 30px;
                background: white;
                border-radius: 8px;
            }}
        </style>
    </head>
    <body>
        <h1>OS Resource Manager Simulator</h1>
        <p>Generated: {escape(report['generated_at'])}</p>

        <h2>CPU Scheduling Analysis</h2>
        <table>
            <tr>
                <th>Algorithm</th>
                <th>Avg Waiting</th>
                <th>Avg Turnaround</th>
                <th>Avg Response</th>
                <th>CPU Utilization</th>
                <th>Throughput</th>
                <th>Makespan</th>
            </tr>
            {cpu_rows}
        </table>

        <h2>CPU Performance Findings</h2>
        <div class="winner">
            Best average waiting time:
            <strong>{escape(winners['best_waiting_time'])}</strong>
        </div>
        <div class="winner">
            Best average turnaround time:
            <strong>{escape(winners['best_turnaround_time'])}</strong>
        </div>
        <div class="winner">
            Best average response time:
            <strong>{escape(winners['best_response_time'])}</strong>
        </div>

        <h2>Memory Management Analysis</h2>
        <table>
            <tr>
                <th>Algorithm</th>
                <th>Utilization</th>
                <th>Processes Allocated</th>
            </tr>
            {memory_rows}
        </table>

        <h2>Deadlock Avoidance</h2>
        <div class="status">
            <strong>System Status: {status}</strong>
            <p>Safe Sequence: {sequence}</p>
        </div>

        <h2>Disk Scheduling Analysis</h2>
        <table>
            <tr><th>Algorithm</th><th>Total Head Movement</th></tr>
            {disk_rows}
        </table>

        <h2>Performance Charts</h2>
        {chart_html}
    </body>
    </html>
    """

    file_path = path / "simulation_report.html"
    file_path.write_text(html, encoding="utf-8")

    return file_path


# ---------------------------------------------------------
# EXPORT EVERYTHING
# ---------------------------------------------------------

def export_all(report, output_dir="outputs"):
    """Generate all report formats and charts."""

    json_file = export_json(report, output_dir)
    csv_file = export_csv(report, output_dir)
    charts = export_charts(report, output_dir)
    html_file = export_html(report, output_dir)

    return {
        "json": json_file,
        "csv": csv_file,
        "html": html_file,
        "charts": charts
    }
