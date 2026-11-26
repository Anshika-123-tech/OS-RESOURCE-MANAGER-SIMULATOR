import json
from pathlib import Path

from os_simulator.logger import log_activity
from os_simulator.analytics import run_analysis, export_all


DATA_FILE = Path("data/sample_dataset.json")
OUTPUT_DIR = Path("outputs")


def load_dataset():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def show_cpu(report):
    print("\n========== CPU SCHEDULING ==========")

    for name, result in report["cpu"].items():
        print(f"\nAlgorithm: {name}")
        print("Average Waiting Time:", result["average_waiting_time"])
        print("Average Turnaround Time:", result["average_turnaround_time"])

        for process in result["processes"]:
            print(
                f"  {process['pid']}: "
                f"Waiting={process['waiting']}, "
                f"Turnaround={process['turnaround']}"
            )


def show_memory(report):
    print("\n========== MEMORY MANAGEMENT ==========")

    for name, result in report["memory"].items():
        print(f"\nStrategy: {name}")
        print("Utilization:", result["utilization_percent"], "%")
        print("Allocated memory:", result["used_memory"])
        print("Free memory:", result["free_memory"])

        for allocation in result["allocations"]:
            print(
                f"  {allocation['process']}: "
                f"{allocation['status']} "
                f"(Block: {allocation['block']})"
            )


def show_deadlock(report):
    result = report["deadlock"]

    print("\n========== DEADLOCK AVOIDANCE ==========")
    print("System status:", result["status"])
    print(
        "Safe sequence:",
        " -> ".join(result["safe_sequence"])
        if result["safe_sequence"] else "Not available"
    )


def show_disk(report):
    print("\n========== DISK SCHEDULING ==========")

    for name, result in report["disk"].items():
        print(f"\nAlgorithm: {name}")
        print("Sequence:", result["sequence"])
        print("Total head movement:", result["total_head_movement"])
        print("Average head movement:", result["average_head_movement"])


def show_dashboard(report):
    print("\n" + "=" * 52)
    print("          OS RESOURCE MANAGER SIMULATOR")
    print("=" * 52)

    print("\nCPU Scheduling:")
    for name, result in report["cpu"].items():
        print(
            f"  {name:<15} "
            f"Waiting: {result['average_waiting_time']:<8} "
            f"Turnaround: {result['average_turnaround_time']}"
        )

    print("\nMemory Management:")
    for name, result in report["memory"].items():
        print(
            f"  {name:<15} "
            f"Utilization: {result['utilization_percent']}%"
        )

    print("\nDeadlock Avoidance:")
    print("  System status:", report["deadlock"]["status"])

    print("\nDisk Scheduling:")
    for name, result in report["disk"].items():
        print(
            f"  {name:<15} "
            f"Head movement: {result['total_head_movement']}"
        )

    print("=" * 52)


def main():
    try:
        dataset = load_dataset()
        report = run_analysis(dataset)
        log_activity("Simulator initialized")

    except (OSError, json.JSONDecodeError, KeyError, ValueError) as error:
        log_activity(
            "Simulator initialization failed",
            "ERROR",
            str(error)
        )
        print("Unable to initialize simulator:", error)
        return

    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Complete system dashboard")
        print("2. CPU scheduling analysis")
        print("3. Memory management analysis")
        print("4. Deadlock avoidance analysis")
        print("5. Disk scheduling analysis")
        print("6. Generate all reports")
        print("7. Exit")

        choice = input("\nEnter your choice (1-7): ").strip()

        if choice == "1":
            show_dashboard(report)
            log_activity("Complete system dashboard viewed")

        elif choice == "2":
            show_cpu(report)
            log_activity("CPU scheduling analysis viewed")

        elif choice == "3":
            show_memory(report)
            log_activity("Memory management analysis viewed")

        elif choice == "4":
            show_deadlock(report)
            log_activity("Deadlock avoidance analysis viewed")

        elif choice == "5":
            show_disk(report)
            log_activity("Disk scheduling analysis viewed")

        elif choice == "6":
            try:
                files = export_all(report, OUTPUT_DIR)
                print("\nReports generated successfully!")

                for name, file_path in files.items():
                    print(f"{name}: {file_path}")

                log_activity(
                    "Report generation completed",
                    details=f"{len(files)} report files generated"
                )

            except OSError as error:
                log_activity(
                    "Report generation failed",
                    "ERROR",
                    str(error)
                )
                print("Report generation failed:", error)

        elif choice == "7":
            log_activity("Simulator shutdown")
            print("Thank you for using OS Resource Manager Simulator.")
            break

        else:
            log_activity(
                "Invalid menu choice",
                "WARNING",
                f"Entered choice: {choice}"
            )
            print("Invalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()