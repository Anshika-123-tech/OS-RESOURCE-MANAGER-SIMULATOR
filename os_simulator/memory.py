
def allocate_memory(blocks, processes, strategy="first_fit"):
    """
    Allocate processes to memory blocks.

    Returns allocation details, remaining block sizes,
    and memory utilization statistics.
    """
    valid_strategies = {"first_fit", "best_fit", "worst_fit"}

    if strategy not in valid_strategies:
        raise ValueError(f"Unknown strategy: {strategy}")

    if any(size <= 0 for size in blocks):
        raise ValueError("Memory block sizes must be positive.")

    if any(size <= 0 for size in processes):
        raise ValueError("Process sizes must be positive.")

    remaining = list(blocks)
    allocations = []

    for process_index, process_size in enumerate(processes):
        suitable = [
            i for i, available in enumerate(remaining)
            if available >= process_size
        ]

        if not suitable:
            allocations.append({
                "process": f"P{process_index + 1}",
                "size": process_size,
                "block": None,
                "status": "Not Allocated"
            })
            continue

        if strategy == "first_fit":
            block_index = suitable[0]

        elif strategy == "best_fit":
            block_index = min(
                suitable, key=lambda i: remaining[i]
            )

        else:
            block_index = max(
                suitable, key=lambda i: remaining[i]
            )

        remaining[block_index] -= process_size

        allocations.append({
            "process": f"P{process_index + 1}",
            "size": process_size,
            "block": block_index + 1,
            "status": "Allocated"
        })

    total_memory = sum(blocks)
    used_memory = total_memory - sum(remaining)

    return {
        "strategy": strategy,
        "allocations": allocations,
        "remaining_blocks": remaining,
        "total_memory": total_memory,
        "used_memory": used_memory,
        "free_memory": sum(remaining),
        "utilization_percent": (
            round(used_memory / total_memory * 100, 2)
            if total_memory else 0
        )
    }


def compare_memory_strategies(blocks, processes):
    """Compare First Fit, Best Fit and Worst Fit."""
    return {
        strategy: allocate_memory(blocks, processes, strategy)
        for strategy in ("first_fit", "best_fit", "worst_fit")
    }
