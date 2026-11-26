
import pytest

from os_simulator.scheduling import (
    fcfs,
    sjf,
    round_robin,
    priority_scheduling,
)
from os_simulator.memory import (
    allocate_memory,
    compare_memory_strategies,
)
from os_simulator.deadlock import banker_safety, request_resources
from os_simulator.disk import (
    fcfs as disk_fcfs,
    sstf,
    scan,
    c_scan,
)


# ---------------- CPU SCHEDULING TESTS ----------------

@pytest.fixture
def processes():
    return [
        {"pid": "P1", "arrival": 0, "burst": 5, "priority": 2},
        {"pid": "P2", "arrival": 1, "burst": 3, "priority": 1},
        {"pid": "P3", "arrival": 2, "burst": 2, "priority": 3},
    ]


def test_fcfs_scheduling(processes):
    result = fcfs(processes)
    assert len(result) == 3
    assert result[0]["pid"] == "P1"
    assert result[0]["completion"] == 5


def test_sjf_scheduling(processes):
    result = sjf(processes)
    assert len(result) == 3
    assert all(item["completion"] >= item["start"] for item in result)


def test_round_robin_scheduling(processes):
    result = round_robin(processes, quantum=2)
    assert "results" in result
    assert "timeline" in result
    assert len(result["results"]) == 3


def test_priority_scheduling(processes):
    result = priority_scheduling(processes)
    assert len(result) == 3
    assert result[0]["pid"] == "P1"


def test_round_robin_invalid_quantum(processes):
    with pytest.raises((ValueError, TypeError)):
        round_robin(processes, quantum=0)


# ---------------- MEMORY MANAGEMENT TESTS ----------------

def test_memory_first_fit():
    result = allocate_memory(
        [100, 500, 200],
        [212, 100],
        strategy="first_fit"
    )
    assert result is not None


def test_memory_comparison():
    result = compare_memory_strategies(
        [100, 500, 200, 300],
        [212, 100]
    )
    assert result is not None


def test_memory_invalid_size():
    with pytest.raises((ValueError, TypeError)):
        allocate_memory([100, 200], [-50], strategy="First Fit")


# ---------------- DEADLOCK TESTS ----------------

def test_banker_safe_state():
    result = banker_safety(
        available=[3, 3, 2],
        allocation=[
            [0, 1, 0],
            [2, 0, 0],
            [3, 0, 2],
            [2, 1, 1],
            [0, 0, 2],
        ],
        maximum=[
            [7, 5, 3],
            [3, 2, 2],
            [9, 0, 2],
            [2, 2, 2],
            [4, 3, 3],
        ],
    )
    assert result["safe"] is True
    assert len(result["safe_sequence"]) == 5


# ---------------- DISK SCHEDULING TESTS ----------------

def test_disk_fcfs():
    result = disk_fcfs([98, 183, 37, 122], 53, 200)
    assert result is not None


def test_disk_sstf():
    result = sstf([98, 183, 37, 122], 53, 200)
    assert result is not None

def test_disk_scan():
    result = scan([98, 183, 37, 122], 53, 200)
    assert result is not None


def test_disk_c_scan():
    result = c_scan([98, 183, 37, 122], 53, 200)
    assert result is not None


def test_disk_invalid_request():
    with pytest.raises((ValueError, TypeError)):
        disk_fcfs([98, -10, 37], 53)

# ---------------- ADDITIONAL BOUNDARY TESTS ----------------

# Memory boundary tests

def test_memory_exact_fit():
    result = allocate_memory(
        [100],
        [100],
        strategy="first_fit"
    )
    assert result["allocations"][0]["status"] == "Allocated"
    assert result["remaining_blocks"] == [0]
    assert result["utilization_percent"] == 100.0


def test_memory_process_too_large():
    result = allocate_memory(
        [100, 200],
        [350],
        strategy="first_fit"
    )
    assert result["allocations"][0]["status"] == "Not Allocated"
    assert result["free_memory"] == 300


def test_memory_zero_block_rejected():
    with pytest.raises(ValueError):
        allocate_memory([0, 100], [50])


def test_memory_empty_input():
    result = allocate_memory([], [])
    assert result["allocations"] == []
    assert result["total_memory"] == 0
    assert result["utilization_percent"] == 0


def test_memory_invalid_strategy():
    with pytest.raises(ValueError):
        allocate_memory([100], [50], strategy="invalid")


# Disk boundary tests

def test_disk_empty_requests():
    result = disk_fcfs([], 50, 200)
    assert result["sequence"] == [50]
    assert result["total_head_movement"] == 0
    assert result["average_head_movement"] == 0


def test_disk_request_at_zero():
    result = disk_fcfs([0], 50, 200)
    assert result["sequence"] == [50, 0]
    assert result["total_head_movement"] == 50


def test_disk_request_at_upper_boundary():
    result = disk_fcfs([199], 50, 200)
    assert result["sequence"] == [50, 199]
    assert result["total_head_movement"] == 149


def test_disk_invalid_head():
    with pytest.raises(ValueError):
        disk_fcfs([50], 200, 200)


def test_disk_invalid_disk_size():
    with pytest.raises(ValueError):
        disk_fcfs([50], 20, 0)


def test_disk_invalid_direction():
    with pytest.raises(ValueError):
        scan([50, 100], 40, 200, direction="up")


def test_c_scan_invalid_direction():
    with pytest.raises(ValueError):
        c_scan([50, 100], 40, 200, direction="up")

# ---------------- CPU BOUNDARY TESTS ----------------

def test_fcfs_empty_processes():
    result = fcfs([])
    assert result == []


def test_sjf_empty_processes():
    result = sjf([])
    assert result == []


def test_priority_empty_processes():
    result = priority_scheduling([])
    assert result == []


def test_round_robin_empty_processes():
    result = round_robin([], quantum=2)
    assert result["results"] == []
    assert result["timeline"] == []


def test_fcfs_process_arriving_later():
    result = fcfs([
        {"pid": "P1", "arrival": 3, "burst": 2, "priority": 1}
    ])
    assert result[0]["start"] == 3
    assert result[0]["completion"] == 5


def test_fcfs_single_process():
    result = fcfs([
        {"pid": "P1", "arrival": 0, "burst": 1, "priority": 1}
    ])
    assert len(result) == 1
    assert result[0]["completion"] == 1

# ---------------- DEADLOCK BOUNDARY TESTS ----------------

def test_banker_unsafe_state():
    result = banker_safety(
        available=[0],
        allocation=[[1], [0]],
        maximum=[[2], [1]]
    )
    assert result["safe"] is False
    assert result["status"] == "UNSAFE"


def test_banker_empty_processes():
    result = banker_safety(
        available=[1],
        allocation=[],
        maximum=[]
    )
    assert result["safe"] is True
    assert result["safe_sequence"] == []


def test_banker_negative_available_resources():
    with pytest.raises(ValueError):
        banker_safety(
            available=[-1],
            allocation=[[0]],
            maximum=[[1]]
        )


def test_banker_invalid_resource_dimensions():
    with pytest.raises(ValueError):
        banker_safety(
            available=[1, 2],
            allocation=[[0]],
            maximum=[[1]]
        )


def test_banker_allocation_exceeds_maximum():
    with pytest.raises(ValueError):
        banker_safety(
            available=[1],
            allocation=[[2]],
            maximum=[[1]]
        )


def test_resource_request_granted():
    result = request_resources(
        available=[1],
        allocation=[[0]],
        maximum=[[1]],
        process_index=0,
        request=[1]
    )
    assert result["granted"] is True


def test_resource_request_exceeds_maximum():
    result = request_resources(
        available=[2],
        allocation=[[0]],
        maximum=[[1]],
        process_index=0,
        request=[2]
    )
    assert result["granted"] is False
    assert result["reason"] == "Request exceeds maximum claim."


def test_resource_request_insufficient_resources():
    result = request_resources(
        available=[0],
        allocation=[[0]],
        maximum=[[1]],
        process_index=0,
        request=[1]
    )
    assert result["granted"] is False
    assert result["reason"] == "Insufficient available resources."


def test_resource_request_invalid_process_index():
    with pytest.raises(ValueError):
        request_resources(
            available=[1],
            allocation=[[0]],
            maximum=[[1]],
            process_index=2,
            request=[0]
        )
def test_logger_records_success():
    from uuid import uuid4
    from os_simulator.logger import log_activity, get_log_file

    marker = f"TEST_SUCCESS_{uuid4().hex}"
    log_activity(marker)

    content = get_log_file().read_text(encoding="utf-8")

    assert marker in content
    assert "INFO" in content


def test_logger_records_warning():
    from uuid import uuid4
    from os_simulator.logger import log_activity, get_log_file

    marker = f"TEST_WARNING_{uuid4().hex}"
    log_activity(marker, "WARNING")

    content = get_log_file().read_text(encoding="utf-8")

    assert marker in content
    assert "WARNING" in content


def test_logger_records_error():
    from uuid import uuid4
    from os_simulator.logger import log_activity, get_log_file

    marker = f"TEST_ERROR_{uuid4().hex}"
    log_activity(marker, "ERROR")

    content = get_log_file().read_text(encoding="utf-8")

    assert marker in content
    assert "ERROR" in content