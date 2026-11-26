
def validate_requests(requests, head, disk_size):
    if disk_size <= 0:
        raise ValueError("Disk size must be positive.")

    if not 0 <= head < disk_size:
        raise ValueError("Initial head position is outside disk bounds.")

    if any(not 0 <= r < disk_size for r in requests):
        raise ValueError("A disk request is outside disk bounds.")


def calculate_result(sequence, requests):
    movement = 0
    current = sequence[0]
    details = []

    for position in sequence[1:]:
        distance = abs(position - current)
        movement += distance

        details.append({
            "from": current,
            "to": position,
            "movement": distance
        })

        current = position

    return {
        "sequence": sequence,
        "movements": details,
        "total_head_movement": movement,
        "average_head_movement": (
            round(movement / len(requests), 2)
            if requests else 0
        )
    }


def fcfs(requests, head, disk_size):
    validate_requests(requests, head, disk_size)
    sequence = [head] + list(requests)
    return calculate_result(sequence, requests)


def sstf(requests, head, disk_size):
    validate_requests(requests, head, disk_size)

    pending = list(requests)
    sequence = [head]
    current = head

    while pending:
        nearest = min(
            pending,
            key=lambda r: (abs(r - current), r)
        )

        sequence.append(nearest)
        pending.remove(nearest)
        current = nearest

    return calculate_result(sequence, requests)


def scan(requests, head, disk_size, direction="left"):
    validate_requests(requests, head, disk_size)

    if direction not in ("left", "right"):
        raise ValueError("Direction must be 'left' or 'right'.")

    left = sorted(r for r in requests if r < head)
    right = sorted(r for r in requests if r >= head)

    sequence = [head]

    if direction == "left":
        sequence.extend(reversed(left))

        if left and sequence[-1] != 0:
            sequence.append(0)

        sequence.extend(right)

    else:
        sequence.extend(right)

        if right and sequence[-1] != disk_size - 1:
            sequence.append(disk_size - 1)

        sequence.extend(reversed(left))

    return calculate_result(sequence, requests)


def c_scan(requests, head, disk_size, direction="right"):
    validate_requests(requests, head, disk_size)

    if direction not in ("left", "right"):
        raise ValueError("Direction must be 'left' or 'right'.")

    left = sorted(r for r in requests if r < head)
    right = sorted(r for r in requests if r >= head)

    sequence = [head]

    if direction == "right":
        sequence.extend(right)

        if left:
            if sequence[-1] != disk_size - 1:
                sequence.append(disk_size - 1)

            sequence.append(0)
            sequence.extend(left)

    else:
        sequence.extend(reversed(left))

        if right:
            if sequence[-1] != 0:
                sequence.append(0)

            sequence.append(disk_size - 1)
            sequence.extend(reversed(right))

    return calculate_result(sequence, requests)


def compare_disk_algorithms(requests, head, disk_size):
    return {
        "FCFS": fcfs(requests, head, disk_size),
        "SSTF": sstf(requests, head, disk_size),
        "SCAN": scan(requests, head, disk_size),
        "C-SCAN": c_scan(requests, head, disk_size)
    }
