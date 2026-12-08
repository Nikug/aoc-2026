import pathlib
import sys
import time
from dataclasses import dataclass
from typing import Literal, cast


@dataclass
class Vector2:
    x: int
    y: int

    def __add__(self, other: Vector2):
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2):
        return Vector2(self.x - other.x, self.y - other.y)


@dataclass
class Node:
    id: int
    connections: list[int]
    position: Vector2 | None = None

    def __repr__(self):
        return f"{self.id}->{self.position}"


def main(filename: str) -> None:
    lines = read_file(filename)

    start = time.perf_counter()
    # result = solve(lines)
    result = solve2(lines)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(lines: list[str]) -> int:
    graph = build_graph(lines)

    # The graph has 4 corners (nodes with 2 connections)
    # So we assume it is a rectangle or square (also based on the given example)
    # Assume one of the corners is top left (0,0) and start assigning
    # coordinates from there
    graph_with_positions = assign_coordinates(graph)
    positions = [
        node.position for node in graph_with_positions.values() if node.position
    ]
    x = max(position.x for position in positions)
    y = max(position.y for position in positions)

    center = Vector2(x // 2, y // 2)
    middle_node = next(
        node for node in graph_with_positions.values() if node.position == center
    )

    return middle_node.id


def solve2(lines: list[str]) -> str:
    graph = build_graph(lines)
    graph_with_positions = assign_coordinates(graph)
    positions = [
        node.position for node in graph_with_positions.values() if node.position
    ]
    x = max(position.x for position in positions)
    y = max(position.y for position in positions)
    size = Vector2(x, y)
    offset = Vector2(size.x // 2, size.y // 2)

    position_1 = Vector2(47, 30)
    position_2 = Vector2(29, 59)
    position_3 = Vector2(56, 35)

    def validate_graph(graph: dict[int, Node]) -> bool:
        return (
            graph[1].position == position_1
            and graph[2].position == position_2
            and graph[3].position == position_3
        )

    def format_output(node: Node) -> str:
        position = cast(Vector2, node.position)
        return f"{position.x},{position.y}"

    # Zero align the grid
    # Try all rotations and flips
    # Calculate offset from id 1, then transform the grid and check other points
    zero_aligned_graph: dict[int, Node] = {}
    for id, node in graph_with_positions.items():
        zero_aligned_graph[id] = Node(
            node.id, node.connections, cast(Vector2, node.position) - offset
        )

    for rotation in [0, 90, 180, 270]:
        rotated: dict[int, Node] = {}
        for id, node in zero_aligned_graph.items():
            rotated[id] = Node(
                node.id,
                node.connections,
                rotate_vector(cast(Vector2, node.position), rotation),
            )

        mirrored_horizontal: dict[int, Node] = {}
        for id, node in rotated.items():
            mirrored_horizontal[id] = Node(
                node.id,
                node.connections,
                mirror_vector(cast(Vector2, node.position), True),
            )

        mirrored_vertical: dict[int, Node] = {}
        for id, node in rotated.items():
            mirrored_vertical[id] = Node(
                node.id,
                node.connections,
                mirror_vector(cast(Vector2, node.position), False),
            )

        offset = position_1 - cast(Vector2, rotated[1].position)
        for node in rotated.values():
            node.position = cast(Vector2, node.position) + offset

        if validate_graph(rotated):
            return format_output(rotated[2026])

        offset = position_1 - cast(Vector2, mirrored_horizontal[1].position)
        for node in mirrored_horizontal.values():
            node.position = cast(Vector2, node.position) + offset

        if validate_graph(mirrored_horizontal):
            return format_output(mirrored_horizontal[2026])

        offset = position_1 - cast(Vector2, mirrored_vertical[1].position)
        for node in mirrored_vertical.values():
            node.position = cast(Vector2, node.position) + offset

        if validate_graph(mirrored_vertical):
            return format_output(mirrored_vertical[2026])

    return "Not found"


def rotate_vector(vector: Vector2, angle: Literal[0, 90, 180, 270]) -> Vector2:
    match angle:
        case 0:
            return vector
        case 90:
            return Vector2(vector.y, -vector.x)
        case 180:
            return Vector2(-vector.x, -vector.y)
        case 270:
            return Vector2(-vector.y, vector.x)


def mirror_vector(vector: Vector2, horizontal: bool) -> Vector2:
    if horizontal:
        return Vector2(-vector.x, vector.y)
    else:
        return Vector2(vector.x, -vector.y)


def assign_coordinates(nodes: dict[int, Node]) -> dict[int, Node]:
    start = next(node for node in nodes.values() if len(node.connections) == 2)
    start.position = Vector2(0, 0)

    left_node = nodes[start.connections[0]]
    left_node.position = Vector2(1, 0)
    down_node = nodes[start.connections[1]]
    down_node.position = Vector2(0, 1)

    assigned_nodes: dict[int, Node] = {
        start.id: start,
        left_node.id: left_node,
        down_node.id: down_node,
    }
    remaining_nodes = [node for node in nodes.values() if node.id not in assigned_nodes]

    while len(remaining_nodes) > 0:
        for i in range(len(remaining_nodes)):
            node = remaining_nodes[i]
            found_nodes = [
                assigned_nodes[id] for id in node.connections if id in assigned_nodes
            ]
            if len(found_nodes) == 1 and (
                len(node.connections) == 2 or len(node.connections) == 3
            ):
                connected_node = found_nodes[0]
                # Single connection handling is used only for expanding edges
                if len(connected_node.connections) != 3:
                    continue

                if connected_node.position and connected_node.position.x == 0:
                    node.position = Vector2(0, connected_node.position.y + 1)
                elif connected_node.position and connected_node.position.y == 0:
                    node.position = Vector2(connected_node.position.x + 1, 0)
                else:
                    continue

                assigned_nodes[node.id] = node
                remaining_nodes.pop(i)
                break
            elif len(found_nodes) == 2:
                node.position = Vector2(
                    max([node.position.x for node in found_nodes if node.position]),
                    max([node.position.y for node in found_nodes if node.position]),
                )
                assigned_nodes[node.id] = node
                remaining_nodes.pop(i)
                break
            elif len(found_nodes) == 3 or len(found_nodes) == 4:
                raise Exception("Should not happen")

    return assigned_nodes


def build_graph(lines: list[str]) -> dict[int, Node]:
    nodes: dict[int, Node] = {}
    for line in lines:
        parts = line.split("-")
        left = int(parts[0])
        right = [int(part) for part in parts[1].split(",")]

        if left not in nodes:
            nodes[left] = Node(left, [])

        for id in right:
            if id not in nodes:
                nodes[id] = Node(id, [])

        for id in right:
            if not id in nodes[left].connections:
                nodes[left].connections.append(id)
            if not left in nodes[id].connections:
                nodes[id].connections.append(left)

    return nodes


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        lines = file.readlines()
        return [line.strip() for line in lines if line.strip()]


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
