"""Shortest valid routes across the synthetic venue graph."""

from __future__ import annotations

import heapq
from collections.abc import Iterable

from .venue_data import EXITS, ROUTE_GRAPH, SYNTHETIC_VENUE_NAME


def calculate_route(
    start_zone: str,
    *,
    destination_exit: str | None = None,
    unavailable_exits: Iterable[str] = (),
    blocked_routes: Iterable[tuple[str, str]] = (),
) -> dict[str, object]:
    unavailable = set(unavailable_exits)
    blocked = {frozenset(edge) for edge in blocked_routes}
    destinations = (
        [destination_exit]
        if destination_exit is not None
        else [exit_name for exit_name in EXITS if exit_name not in unavailable]
    )

    if start_zone not in ROUTE_GRAPH or start_zone in EXITS:
        return _no_route("Unknown starting zone")
    if destination_exit is not None and destination_exit not in EXITS:
        return _no_route("Unknown destination exit")
    if not destinations:
        return _no_route("No exits are available")

    distances = {start_zone: 0}
    previous: dict[str, str] = {}
    queue: list[tuple[int, str]] = [(0, start_zone)]

    while queue:
        distance, node = heapq.heappop(queue)
        if distance != distances.get(node):
            continue
        if node in destinations and node not in unavailable:
            path = [node]
            while path[-1] != start_zone:
                path.append(previous[path[-1]])
            path.reverse()
            return {
                "status": "ok",
                "venue": SYNTHETIC_VENUE_NAME,
                "route": path,
                "exit": node,
                "total_weight": distance,
                "weight_unit": "illustrative units",
                "disclaimer": (
                    "Decision support on synthetic venue data only; not a "
                    "certified emergency routing system."
                ),
            }

        for neighbor, weight in ROUTE_GRAPH[node]:
            if neighbor in unavailable or frozenset((node, neighbor)) in blocked:
                continue
            candidate = distance + weight
            if candidate < distances.get(neighbor, float("inf")):
                distances[neighbor] = candidate
                previous[neighbor] = node
                heapq.heappush(queue, (candidate, neighbor))

    return _no_route("No valid route to an available exit")


def _no_route(reason: str) -> dict[str, object]:
    return {
        "status": "no_route",
        "venue": SYNTHETIC_VENUE_NAME,
        "route": None,
        "exit": None,
        "total_weight": None,
        "reason": reason,
        "disclaimer": (
            "Decision support on synthetic venue data only; not a certified "
            "emergency routing system."
        ),
    }
