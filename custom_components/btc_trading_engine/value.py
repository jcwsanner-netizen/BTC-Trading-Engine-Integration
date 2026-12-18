"""Helpers for safely reading nested values from the engine status payload."""


def get_nested_value(data, path):
    """Return a nested dictionary value, or None when the path is absent."""
    value = data
    for part in path:
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value
