"""Clearly labelled synthetic venue data for decision-support examples."""

SYNTHETIC_VENUE_NAME = "Synthetic Stadium Demo (not a real venue)"

MONITORED_ZONES = (
    "North Concourse",
    "East Concourse",
    "Central Plaza",
    "South Concourse",
    "West Concourse",
)

EXITS = ("Exit North", "Exit East", "Exit South", "Exit West")

# Undirected edges with illustrative travel weights; not measured distances.
ROUTE_GRAPH: dict[str, tuple[tuple[str, int], ...]] = {
    "North Concourse": (
        ("Central Plaza", 4),
        ("West Concourse", 6),
        ("Exit North", 3),
    ),
    "East Concourse": (
        ("Central Plaza", 3),
        ("South Concourse", 5),
        ("Exit East", 2),
    ),
    "Central Plaza": (
        ("North Concourse", 4),
        ("East Concourse", 3),
        ("South Concourse", 4),
        ("West Concourse", 3),
    ),
    "South Concourse": (
        ("Central Plaza", 4),
        ("East Concourse", 5),
        ("West Concourse", 6),
        ("Exit South", 2),
    ),
    "West Concourse": (
        ("Central Plaza", 3),
        ("North Concourse", 6),
        ("South Concourse", 6),
        ("Exit West", 2),
    ),
    "Exit North": (("North Concourse", 3),),
    "Exit East": (("East Concourse", 2),),
    "Exit South": (("South Concourse", 2),),
    "Exit West": (("West Concourse", 2),),
}
