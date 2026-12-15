"""Synthetic exercise. Return the number of batches needed, including a partial one."""


def batches(count, size):
    if count < 0 or size <= 0:
        raise ValueError("invalid count or size")
    return count // size


if __name__ == "__main__":
    assert batches(5, 2) == 3, batches(5, 2)
