# OS Resource Manager Simulator
## Project Technical Report

### 1. Introduction
The OS Resource Manager Simulator is a Python-based educational application that demonstrates essential operating system resource-management techniques. It implements CPU scheduling, memory allocation, deadlock avoidance, and disk scheduling. It provides graphical and command-line interfaces for executing simulations, comparing algorithms, visualizing results, and generating reports.

### 2. Objectives
- Implement major operating system resource-management algorithms.
- Compare CPU scheduling techniques.
- Analyze memory allocation strategies.
- Demonstrate deadlock avoidance using the Banker's Algorithm.
- Compare disk scheduling algorithms.
- Generate performance metrics, charts, and reports.
- Improve reliability through validation, exception handling, and activity logging.

### 3. Technologies Used
| Technology | Purpose |
|---|---|
| Python | Core development |
| CustomTkinter | Graphical interface |
| Matplotlib | Data visualization |
| JSON | Input dataset |
| CSV | Comparison exports |
| HTML | Report generation |
| Pytest | Automated testing |
| Bash | Launcher support |

### 4. System Architecture
The application follows a modular architecture.

- `app.py` - Application entry point.
- `scheduling.py` - CPU scheduling algorithms.
- `memory.py` - Memory allocation strategies.
- `deadlock.py` - Banker's Algorithm and resource requests.
- `disk.py` - Disk scheduling algorithms.
- `analytics.py` - Performance analysis and report generation.
- `cli.py` - Command-line interface.
- `gui.py` - Graphical user interface.
- `logger.py` - Activity logging.
- `tests/test_simulator.py` - Automated test suite.

### 5. Implementation and Algorithms

#### 5.1 CPU Scheduling
Implemented algorithms:
- First Come First Serve (FCFS)
- Shortest Job First (SJF), non-preemptive
- Priority Scheduling, non-preemptive
- Round Robin (RR)

Performance is evaluated using waiting time, turnaround time, response time, CPU utilization, and throughput.

Sample results:

| Algorithm | Average Waiting Time | Average Turnaround Time |
|---|---:|---:|
| FCFS | 4.75 | 8.75 |
| SJF | 4.00 | 8.00 |
| Priority | 5.50 | 9.50 |
| Round Robin | 5.00 | 9.00 |

For the supplied dataset, SJF produces the lowest average waiting and turnaround times.

#### 5.2 Memory Management
Implemented strategies:
- First Fit
- Best Fit
- Worst Fit

Sample memory utilization:

| Strategy | Utilization |
|---|---:|
| First Fit | 43.59% |
| Best Fit | 68.65% |
| Worst Fit | 43.59% |

Best Fit achieves the highest utilization for the supplied dataset.

#### 5.3 Deadlock Avoidance
The deadlock module implements the Banker's Safety Algorithm.

The remaining resource requirement is calculated using:

**Need = Maximum - Allocation**

The algorithm checks whether the system is in a safe state and determines a safe execution sequence. It also validates resource requests before approving allocation.

The supplied dataset produces a SAFE state.

#### 5.4 Disk Scheduling
Implemented algorithms:
- FCFS
- SSTF
- SCAN
- C-SCAN

Sample total disk-head movement:

| Algorithm | Head Movement |
|---|---:|
| FCFS | 640 |
| SSTF | 236 |
| SCAN | 236 |
| C-SCAN | 382 |

SSTF and SCAN produce the lowest head movement for the supplied dataset.

### 6. Performance Analysis
The analytics module executes the implemented algorithms using a common dataset to support consistent comparisons.

Generated outputs include:
- CPU waiting-time chart.
- CPU turnaround-time chart.
- CPU response-time chart.
- CPU utilization chart.
- Memory utilization chart.
- Disk head movement chart.
- CSV comparison data.
- JSON simulation results.
- HTML analytical report.

### 7. Testing and Reliability
The project uses Pytest for automated testing.

Testing covers:
- CPU scheduling correctness.
- Memory allocation and invalid inputs.
- Safe and unsafe deadlock scenarios.
- Resource-request validation.
- Disk scheduling and boundary conditions.
- Empty inputs and invalid parameters.
- Activity logging for success, warning, and error events.

**Automated testing result: 44 tests passed.**

Input validation and exception handling are implemented to improve reliability.

### 8. Activity Logging
The simulator maintains an activity log at `logs/activity.log`.

It records:
- Simulator initialization and shutdown.
- Resource-management module execution.
- Report generation.
- Invalid menu selections.
- Warning and error events.

Each entry contains a timestamp, severity level, and activity description.

### 9. Application Interfaces

**Graphical User Interface (GUI):**
- Dashboard and resource summaries.
- Individual simulation modules.
- Charts and algorithm comparisons.
- Report generation and export.

**Command-Line Interface (CLI):**
- Menu-driven navigation.
- Access to resource-management modules.
- Performance summaries.
- Report generation.

### 10. Limitations
- The application uses a predefined sample dataset by default.
- It simulates resource-management concepts rather than controlling actual operating system resources.
- Results depend on the supplied simulation inputs.
- The application is intended for educational and analytical purposes.

### 11. Future Enhancements
- User-defined datasets.
- Additional CPU scheduling algorithms.
- Advanced memory fragmentation analysis.
- Interactive process simulation.
- Expanded performance analytics.
- Database-backed simulation history.
- Additional report export formats.

### 12. Conclusion
The OS Resource Manager Simulator demonstrates the implementation and comparative analysis of important operating system resource-management algorithms.

By combining modular Python development, graphical and command-line interfaces, automated testing, activity logging, and report generation, the project provides an integrated environment for understanding CPU scheduling, memory allocation, deadlock avoidance, and disk scheduling.

The project demonstrates how different resource-management strategies can be evaluated using common datasets and measurable performance metrics.

---
**Project:** OS Resource Manager Simulator  
**Domain:** Operating Systems  
**Implementation Language:** Python  
**Testing Framework:** Pytest
