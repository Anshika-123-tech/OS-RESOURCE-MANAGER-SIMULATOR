# OS Resource Manager Simulator
## Project Technical Report

### 1. Introduction

The **OS Resource Manager Simulator** is a Python-based educational application designed to demonstrate and analyze essential operating system resource-management techniques.

The simulator implements CPU scheduling, memory allocation, deadlock avoidance, and disk scheduling algorithms. It provides both command-line and graphical interfaces, allowing users to execute simulations, compare algorithm performance, visualize results, and generate analytical reports.

### 2. Objectives

- Understand and simulate major operating system resource-management concepts.
- Implement multiple CPU scheduling algorithms.
- Compare memory allocation strategies.
- Demonstrate deadlock avoidance using the Banker's Algorithm.
- Analyze disk scheduling techniques.
- Generate performance metrics, charts, and reports.
- Improve reliability through input validation, exception handling, and activity logging.

### 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| CustomTkinter | Graphical user interface |
| Matplotlib | Charts and visualizations |
| JSON | Simulation input data |
| CSV | Algorithm comparison exports |
| HTML | Analytical report generation |
| Pytest | Automated testing |
| Bash | Cross-platform launcher support |

### 4. System Architecture

The project follows a modular architecture in which each resource-management function is implemented separately.

**Main components:**

1. `app.py` – Application entry point.
2. `scheduling.py` – CPU scheduling algorithms.
3. `memory.py` – Memory allocation strategies.
4. `deadlock.py` – Banker's Algorithm and resource-request handling.
5. `disk.py` – Disk scheduling algorithms.
6. `analytics.py` – Performance analysis and report generation.
7. `cli.py` – Command-line interface.
8. `gui.py` – Graphical user interface.
9. `logger.py` – Activity logging.
10. `tests/test_simulator.py` – Automated test suite.

### 5. Implementation and Algorithms

#### 5.1 CPU Scheduling

The simulator implements four CPU scheduling algorithms:

- First Come First Serve (FCFS)
- Shortest Job First (SJF), non-preemptive
- Priority Scheduling, non-preemptive
- Round Robin (RR)

Performance is evaluated using waiting time, turnaround time, response time, CPU utilization, and throughput.

**Sample results:**

| Algorithm | Average Waiting Time | Average Turnaround Time |
|---|---:|---:|
| FCFS | 4.75 | 8.75 |
| SJF | 4.00 | 8.00 |
| Priority | 5.50 | 9.50 |
| Round Robin | 5.00 | 9.00 |

For the sample dataset, SJF achieves the lowest average waiting and turnaround times.

#### 5.2 Memory Management

The memory module implements:

- First Fit
- Best Fit
- Worst Fit

The strategies are compared using memory utilization and allocation results.

**Sample memory utilization:**

| Strategy | Utilization |
|---|---:|
| First Fit | 43.59% |
| Best Fit | 68.65% |
| Worst Fit | 43.59% |

For the supplied dataset, Best Fit achieves the highest memory utilization.

#### 5.3 Deadlock Avoidance

The deadlock module implements the Banker's Safety Algorithm.

It calculates the remaining resource requirements using:

**Need = Maximum - Allocation**

The system checks whether a safe execution sequence exists before approving resource allocation requests.

For the sample dataset, the system reports a SAFE state and produces a safe execution sequence.

#### 5.4 Disk Scheduling

The disk module implements:

- FCFS
- SSTF
- SCAN
- C-SCAN

The algorithms are evaluated using total disk-head movement.

**Sample results:**

| Algorithm | Total Head Movement |
|---|---:|
| FCFS | 640 |
| SSTF | 236 |
| SCAN | 236 |
| C-SCAN | 382 |

For the supplied dataset, SSTF and SCAN produce the lowest head movement.

### 6. Performance Analysis

The analytics module executes the implemented algorithms on a common sample dataset to support consistent comparisons.

The system calculates performance metrics, identifies algorithm results, and generates visual comparisons.

Generated outputs include:

- CPU waiting-time chart
- CPU turnaround-time chart
- CPU response-time chart
- CPU utilization chart
- Memory utilization chart
- Disk head movement chart
- CSV comparison data
- JSON simulation results
- HTML analytical report

### 7. Testing and Reliability

The project includes automated tests using Pytest.

Testing covers:

- Correctness of CPU scheduling algorithms.
- Memory allocation and invalid input handling.
- Safe and unsafe deadlock scenarios.
- Resource-request validation.
- Disk scheduling and boundary conditions.
- Empty inputs and invalid parameters.
- Activity logging for success, warning, and error events.

**Test execution result: 44 tests passed.**

Input validation and exception handling are incorporated into the resource-management modules to improve application reliability.

### 8. Activity Logging

The simulator maintains an activity log in `logs/activity.log`.

The logging system records important application events, including:

- Simulator initialization and shutdown.
- Resource-management module execution.
- Report generation.
- Invalid menu selections.
- Warning and error conditions.

Each entry includes a timestamp, severity level, and activity description.

### 9. Application Interfaces

The application supports two interfaces:

**Graphical User Interface (GUI):**
- Dashboard with resource-management summaries.
- Individual simulation modules.
- Charts and visual comparisons.
- Report generation and export.

**Command-Line Interface (CLI):**
- Menu-driven navigation.
- Access to individual resource-management modules.
- Performance summaries.
- Report generation.

### 10. Limitations

- The simulator uses a predefined sample dataset by default.
- The algorithms demonstrate simplified operating system resource-management models rather than controlling actual operating system resources.
- Performance measurements depend on the supplied simulation inputs.
- The application is intended for educational and analytical purposes.

### 11. Future Enhancements

- Support for user-defined datasets.
- Additional CPU scheduling algorithms.
- More advanced memory allocation and fragmentation analysis.
- Interactive process simulation.
- Expanded performance analytics.
- Database-backed simulation history.
- Additional export formats.

### 12. Conclusion

The OS Resource Manager Simulator demonstrates the implementation and comparative analysis of important operating system resource-management algorithms.

By combining modular Python implementation, graphical and command-line interfaces, automated testing, activity logging, and report generation, the project provides an integrated environment for understanding CPU scheduling, memory allocation, deadlock avoidance, and disk scheduling.

The project successfully demonstrates how different resource-management strategies can be evaluated using common datasets and measurable performance metrics.

---

**Project:** OS Resource Manager Simulator  
**Domain:** Operating Systems  
**Implementation Language:** Python  
**Testing Framework:** Pytest
