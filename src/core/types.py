"""Data shared by capture backends and the later vision pipeline."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Frame:
    """One acquired image; timestamp is monotonic arrival time in milliseconds.

    ``timestamp_ms`` is measured on this host after acquisition, not the camera's
    capture time or a wall-clock date. The frozen envelope does not make the
    underlying image array immutable.
    """

    frame_id: int
    timestamp_ms: int
    image: Any
