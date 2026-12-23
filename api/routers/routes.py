"""Synthetic-venue weighted route calculation."""

from fastapi import APIRouter, HTTPException

from core.routing import calculate_route
from core.venue_data import EXITS, ROUTE_GRAPH

from ..schemas import RouteRequest

router = APIRouter(prefix="/routes", tags=["routes"])


@router.post("/calculate")
def post_route(request: RouteRequest) -> dict:
    invalid_exits = set(request.unavailable_exits) - set(EXITS)
    if invalid_exits:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown exits: {', '.join(sorted(invalid_exits))}",
        )
    valid_edges = {
        frozenset((node, neighbor))
        for node, neighbors in ROUTE_GRAPH.items()
        for neighbor, _ in neighbors
    }
    invalid_blocks = [
        (block.from_node, block.to_node)
        for block in request.blocked_routes
        if frozenset((block.from_node, block.to_node)) not in valid_edges
    ]
    if invalid_blocks:
        raise HTTPException(
            status_code=422,
            detail="Blocked routes must identify a direct edge in the synthetic venue graph",
        )
    return calculate_route(
        request.start_zone,
        destination_exit=request.destination_exit,
        unavailable_exits=request.unavailable_exits,
        blocked_routes=[
            (route.from_node, route.to_node) for route in request.blocked_routes
        ],
    )
