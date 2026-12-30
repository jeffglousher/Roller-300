"""Offline reference for the two telemetry inputs. No transport, command or UI code.

The caller owns the selected, already commissioned pack object and creates a fresh
session when the pack changes or the link reconnects. Poll even without callbacks.
A packet timestamp is required because connection alone is not a battery reading.
"""
from datetime import datetime
from math import isfinite
from typing import Protocol

class PrimeReport(Protocol):
    # Public, read-only properties of SolixBLE 3.9.0 PrimePowerBank20k
    @property
    def connected(self) -> bool: ...
    @property
    def available(self) -> bool: ...
    @property
    def last_update(self) -> datetime | None: ...
    @property
    def battery_percentage(self) -> int: ...


def pack_percent(report: PrimeReport | None, *, selected_id: str, source_id: str,
                 session_start: datetime, now: datetime, timeout_s: float = 10) -> int | None:
    """Current pack-reported percent or unknown. Times share the library's local clock.
    IDs come from the vehicle configuration and the report's paired device respectively.
    """
    if report is None or not selected_id or source_id != selected_id:
        return None
    if not isfinite(timeout_s) or timeout_s <= 0:
        return None
    try:
        stamp = report.last_update
        if not report.connected or not report.available or stamp is None:
            return None
        if stamp <= session_start or not 0 <= (now-stamp).total_seconds() < timeout_s:
            return None
        value = report.battery_percentage
        if type(value) is not int or not 0 <= value <= 100:
            return None
        if not report.available or not report.connected or stamp != report.last_update:
            return None
        return value
    except (KeyError, IndexError, TypeError, AttributeError, ValueError, OverflowError):
        return None


def board_watts(volts: float, amps: float, *, age_s: float, valid: bool) -> float | None:
    """Calibrated Pixracer bus V and A only. Caller checks FC power-good and ADC validity.
    The board here has a unidirectional input. A negative sentinel is not charging.
    """
    if not valid or not all(isfinite(v) for v in (volts, amps, age_s)):
        return None
    if volts <= 0 or amps < 0 or not 0 <= age_s < 2:
        return None
    watts = volts * amps
    return watts if isfinite(watts) else None
