"""数学常量、阈值、枚举."""

from enum import Enum


class SystemMode(Enum):
    OBSERVE = "observe"
    THROTTLE = "throttle"
    ISOLATE = "isolate"
    SHUTDOWN = "shutdown"
