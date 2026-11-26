
def fcfs(processes):
    """First Come First Served CPU scheduling."""
    jobs = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    current_time = 0
    results = []

    for job in jobs:
        start = max(current_time, job["arrival"])
        completion = start + job["burst"]
        turnaround = completion - job["arrival"]
        waiting = turnaround - job["burst"]

        results.append({
            "pid": job["pid"],
            "start": start,
            "completion": completion,
            "waiting": waiting,
            "turnaround": turnaround
        })
        current_time = completion

    return results


def sjf(processes):
    """Non-preemptive Shortest Job First scheduling."""
    pending = [dict(p) for p in processes]
    current_time = 0
    results = []

    while pending:
        available = [
            p for p in pending if p["arrival"] <= current_time
        ]

        if not available:
            current_time = min(p["arrival"] for p in pending)
            continue

        job = min(
            available,
            key=lambda p: (p["burst"], p["arrival"], p["pid"])
        )

        start = current_time
        completion = start + job["burst"]
        turnaround = completion - job["arrival"]

        results.append({
            "pid": job["pid"],
            "start": start,
            "completion": completion,
            "waiting": start - job["arrival"],
            "turnaround": turnaround
        })

        current_time = completion
        pending.remove(job)

    return results


def round_robin(processes, quantum=2):
    """Preemptive Round Robin scheduling."""
    if quantum <= 0:
        raise ValueError("Time quantum must be greater than zero.")

    jobs = sorted(
        [dict(p) for p in processes],
        key=lambda p: (p["arrival"], p["pid"])
    )

    remaining = {p["pid"]: p["burst"] for p in jobs}
    completion_times = {}
    first_start = {}
    timeline = []
    ready = []
    current_time = 0
    index = 0

    while index < len(jobs) or ready:
        if not ready and index < len(jobs):
            current_time = max(current_time, jobs[index]["arrival"])

        while index < len(jobs) and jobs[index]["arrival"] <= current_time:
            ready.append(jobs[index])
            index += 1

        if not ready:
            continue

        job = ready.pop(0)
        pid = job["pid"]
        first_start.setdefault(pid, current_time)

        run_time = min(quantum, remaining[pid])
        start = current_time
        current_time += run_time
        remaining[pid] -= run_time

        timeline.append({
            "pid": pid,
            "start": start,
            "end": current_time
        })

        while index < len(jobs) and jobs[index]["arrival"] <= current_time:
            ready.append(jobs[index])
            index += 1

        if remaining[pid] > 0:
            ready.append(job)
        else:
            completion_times[pid] = current_time

    results = []

    for job in jobs:
        pid = job["pid"]
        turnaround = completion_times[pid] - job["arrival"]

        results.append({
            "pid": pid,
            "start": first_start[pid],
            "completion": completion_times[pid],
            "waiting": turnaround - job["burst"],
            "turnaround": turnaround
        })

    return {"results": results, "timeline": timeline}


def priority_scheduling(processes):
    """Non-preemptive priority scheduling; lower number means higher priority."""
    pending = [dict(p) for p in processes]
    current_time = 0
    results = []

    while pending:
        available = [
            p for p in pending if p["arrival"] <= current_time
        ]

        if not available:
            current_time = min(p["arrival"] for p in pending)
            continue

        job = min(
            available,
            key=lambda p: (p["priority"], p["arrival"], p["pid"])
        )

        start = current_time
        completion = start + job["burst"]
        turnaround = completion - job["arrival"]

        results.append({
            "pid": job["pid"],
            "start": start,
            "completion": completion,
            "waiting": start - job["arrival"],
            "turnaround": turnaround
        })

        current_time = completion
        pending.remove(job)

    return results


def get_gantt_timeline(processes, algorithm="FCFS", quantum=2):
    """
    Return a common timeline format for GUI Gantt charts.

    Each segment contains:
    pid, start, end.
    IDLE segments represent unused CPU time.
    """
    algorithm = algorithm.strip().upper()

    if algorithm == "FCFS":
        result = fcfs(processes)
    elif algorithm == "SJF":
        result = sjf(processes)
    elif algorithm in ("PRIORITY", "PRIORITY SCHEDULING"):
        result = priority_scheduling(processes)
    elif algorithm in ("ROUND ROBIN", "RR"):
        rr_data = round_robin(processes, quantum)
        raw_timeline = rr_data["timeline"]

        timeline = []
        current_time = 0

        for segment in raw_timeline:
            if segment["start"] > current_time:
                timeline.append({
                    "pid": "IDLE",
                    "start": current_time,
                    "end": segment["start"]
                })

            timeline.append(segment)
            current_time = segment["end"]

        return timeline
    else:
        raise ValueError(f"Unknown scheduling algorithm: {algorithm}")

    timeline = []
    current_time = 0

    for item in result:
        if item["start"] > current_time:
            timeline.append({
                "pid": "IDLE",
                "start": current_time,
                "end": item["start"]
            })

        timeline.append({
            "pid": item["pid"],
            "start": item["start"],
            "end": item["completion"]
        })

        current_time = item["completion"]

    return timeline
