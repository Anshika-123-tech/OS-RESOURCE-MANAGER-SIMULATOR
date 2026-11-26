# OS Resource Manager Simulator

A Python-based Operating System Resource Management Simulator designed to demonstrate, analyze, and compare fundamental OS resource-management algorithms through an interactive graphical interface and command-line interface.

## Project Overview

The OS Resource Manager Simulator provides an integrated environment for understanding how operating systems allocate and manage critical resources. It implements CPU scheduling, memory allocation, deadlock avoidance, and disk scheduling algorithms, along with analytical reports and visual comparisons.

The project combines algorithm implementation, performance analysis, visualization, testing, and activity logging into one application.

## Key Features

- **CPU Scheduling:** FCFS, SJF, Priority Scheduling, and Round Robin.
- **Memory Management:** First Fit, Best Fit, and Worst Fit allocation strategies.
- **Deadlock Avoidance:** Banker's Algorithm with safe-state detection and resource-request handling.
- **Disk Scheduling:** FCFS, SSTF, SCAN, and C-SCAN.
- **Performance Analytics:** Waiting time, turnaround time, response time, CPU utilization, memory utilization, and disk head movement.
- **Interactive GUI:** Desktop interface built using CustomTkinter.
- **CLI Interface:** Menu-driven terminal interface.
- **Data Visualization:** Comparative charts using Matplotlib.
- **Report Generation:** JSON, CSV, and HTML reports.
- **Activity Logging:** Timestamped INFO, WARNING, and ERROR records.
- **Automated Testing:** Pytest-based validation of algorithms and edge cases.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| GUI Framework | CustomTkinter |
| Data Visualization | Matplotlib |
| Data Format | JSON |
| Report Formats | JSON, CSV, HTML |
| Testing Framework | Pytest |
| Shell Integration | Bash |
| Development Environment | Visual Studio Code |

## Project Architecture

```text
OS_Resource_Manager/
│
├── app.py
├── requirements.txt
├── README.md
├── REPORT.md
├── run.sh
│
├── os_simulator/
│   ├── __init__.py
│   ├── scheduling.py
│   ├── memory.py
│   ├── deadlock.py
│   ├── disk.py
│   ├── analytics.py
│   ├── logger.py
│   ├── cli.py
│   └── gui.py
│
├── data/
│   └── sample_dataset.json
│
├── tests/
│   └── test_simulator.py
│
├── outputs/
├── logs/
│   └── activity.log
│
└── screenshots/
```

## Implemented Algorithms

### 1. CPU Scheduling

- First Come First Serve (FCFS)
- Shortest Job First (SJF)
- Priority Scheduling
- Round Robin

Performance metrics include average waiting time, turnaround time, response time, CPU utilization, and throughput.

### 2. Memory Management

- First Fit
- Best Fit
- Worst Fit

The module evaluates allocation success, used memory, free memory, and memory utilization.

### 3. Deadlock Avoidance

Banker's Algorithm is implemented to determine whether a system is in a safe state. The module also supports resource-request validation.

### 4. Disk Scheduling

- First Come First Serve (FCFS)
- Shortest Seek Time First (SSTF)
- SCAN
- C-SCAN

The module compares disk head movement and average head movement.

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- pip
- Git (optional)

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd OS_Resource_Manager
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

### Launch the GUI

```bash
python app.py --gui
```

### Launch the CLI

```bash
python app.py
```

The CLI provides a menu for accessing the system dashboard, individual resource-management modules, and report generation.

## Running Automated Tests

Execute the complete test suite using:

```bash
python -m pytest -v
```

The current test suite contains **44 passing tests**, covering scheduling, memory allocation, deadlock avoidance, disk scheduling, input validation, boundary conditions, and activity logging.
## Generated Reports

The application generates reports in the `outputs/` directory:

- `simulation_report.json` - Complete simulation results.
- `algorithm_comparison.csv` - Algorithm comparison data.
- `simulation_report.html` - HTML analytical report.
- CPU scheduling charts.
- Memory utilization chart.
- Disk head movement chart.

## Activity Logging

The application maintains a timestamped activity log at:

```text
logs/activity.log
```

The logging system records:

- Simulator initialization and shutdown.
- Resource-management module access.
- Report generation.
- Invalid menu choices.
- Operational errors.

Log entries use INFO, WARNING, and ERROR severity levels.

## Project Objectives

1. Simulate fundamental operating system resource-management algorithms.
2. Compare algorithm performance using a common dataset.
3. Analyze resource utilization and scheduling efficiency.
4. Demonstrate deadlock avoidance and safe-state detection.
5. Provide analytical reports and visualizations.
6. Validate correctness through automated testing.
7. Maintain traceable application activity logs.

## Future Enhancements

- Dynamic process and resource input.
- Additional preemptive CPU scheduling algorithms.
- Advanced memory-management techniques.
- Additional disk scheduling strategies.
- Exportable PDF reports.
- Extended performance benchmarking.

## Testing Status

The current automated test suite contains **44 passing tests**.

Testing covers CPU scheduling, memory allocation, deadlock avoidance, disk scheduling, validation, boundary conditions, and activity logging.

## Project Status

Core implementation and automated testing have been completed. Documentation, demonstration evidence, and final evaluation preparation are in progress.

---

*OS Resource Manager Simulator - An educational platform for understanding and analyzing operating system resource-management techniques.*