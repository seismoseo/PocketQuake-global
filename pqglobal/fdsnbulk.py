"""Bulk FDSN station requests when a service answers 'no data' for a whole request.

SCEDC's station service (checked 2026-11-29) answers HTTP 204 for a whole bulk request when one of its
stations is unknown to it, where NCEDC returns the stations it has. Taken as "nothing here", such an answer
drops every station of the request: in the Manhattan Beach test one NSMP station unknown to SCEDC (NP.5080)
removed the 27 other stations of its 40-line request, 12 of them picked stations within 60 km. So a 'no data'
answer to a request of several lines is split in halves, down to single lines: only the lines that really
have no data are lost. A service that returns partial results (NCEDC) never gets here unless no line has
data, so its results do not change. (SCEDC's dataselect service does return partial results.)
"""
from __future__ import annotations

from obspy.clients.fdsn.header import FDSNNoDataException


def is_no_data(e: Exception) -> bool:
    """The service has nothing for the request (HTTP 204 / 'No data'), as opposed to a failure."""
    return isinstance(e, FDSNNoDataException) or "No data" in str(e) or "204" in str(e)


def bulk(call, lines, empty):
    """call(lines) for a list of bulk-request lines; results combine with '+' (e.g. Inventory).
    A 'no data' answer to several lines is split in halves; one line without data gives empty()."""
    try:
        return call(lines)
    except Exception as e:  # noqa: BLE001  (only 'no data' is handled here; everything else is raised)
        if not is_no_data(e):
            raise
        if len(lines) <= 1:
            return empty()
        h = len(lines) // 2
        return bulk(call, lines[:h], empty) + bulk(call, lines[h:], empty)
