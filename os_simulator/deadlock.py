
def calculate_need(allocation, maximum):
    """Calculate remaining resource needs for every process."""
    if len(allocation) != len(maximum):
        raise ValueError("Allocation and maximum must have equal rows.")

    need = []

    for allocated, maximum_row in zip(allocation, maximum):
        if len(allocated) != len(maximum_row):
            raise ValueError("Resource dimensions must match.")

        if any(a < 0 or m < 0 or a > m
               for a, m in zip(allocated, maximum_row)):
            raise ValueError("Invalid allocation or maximum values.")

        need.append([
            m - a for a, m in zip(allocated, maximum_row)
        ])

    return need


def banker_safety(available, allocation, maximum):
    """
    Determine whether the system is in a safe state.

    Returns the safety status, safe sequence, and remaining needs.
    """
    if not available or any(value < 0 for value in available):
        raise ValueError("Available resources must be non-negative.")

    resource_count = len(available)

    for row in allocation + maximum:
        if len(row) != resource_count:
            raise ValueError("All resource vectors must have equal length.")

    if len(allocation) != len(maximum):
        raise ValueError("Allocation and maximum must have equal rows.")

    need = calculate_need(allocation, maximum)
    work = list(available)
    finished = [False] * len(allocation)
    safe_sequence = []

    while len(safe_sequence) < len(allocation):
        progress = False

        for i in range(len(allocation)):
            if finished[i]:
                continue

            can_finish = all(
                need[i][j] <= work[j]
                for j in range(resource_count)
            )

            if can_finish:
                work = [
                    work[j] + allocation[i][j]
                    for j in range(resource_count)
                ]

                finished[i] = True
                safe_sequence.append(f"P{i}")
                progress = True

        if not progress:
            break

    is_safe = all(finished)

    return {
        "safe": is_safe,
        "status": "SAFE" if is_safe else "UNSAFE",
        "safe_sequence": safe_sequence,
        "need": need,
        "available": available
    }


def request_resources(available, allocation, maximum, process_index, request):
    """Check whether a resource request can be granted safely."""
    if not 0 <= process_index < len(allocation):
        raise ValueError("Invalid process index.")

    if len(request) != len(available):
        raise ValueError("Request dimensions must match resources.")

    need = calculate_need(allocation, maximum)

    if any(r < 0 for r in request):
        raise ValueError("Resource requests cannot be negative.")

    if any(request[j] > need[process_index][j]
           for j in range(len(request))):
        return {"granted": False, "reason": "Request exceeds maximum claim."}

    if any(request[j] > available[j]
           for j in range(len(request))):
        return {"granted": False, "reason": "Insufficient available resources."}

    new_available = [
        available[j] - request[j] for j in range(len(request))
    ]

    new_allocation = [row[:] for row in allocation]
    new_allocation[process_index] = [
        new_allocation[process_index][j] + request[j]
        for j in range(len(request))
    ]

    result = banker_safety(new_available, new_allocation, maximum)

    return {
        "granted": result["safe"],
        "reason": (
            "Request granted. System remains safe."
            if result["safe"]
            else "Request denied. System would become unsafe."
        ),
        "safety_result": result
    }
