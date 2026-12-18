import pathlib
import sys
import time
from dataclasses import dataclass
from enum import Enum


class RoomSchematic:
    def __init__(self, name: str, recursive: list[list[str]], mundane: list[list[str]]):
        self.name = name
        self.recursive = recursive
        self.mundane = mundane

    def print(self):
        print(self.name)
        for line in self.recursive:
            print("".join(line))
        print()
        for line in self.mundane:
            print("".join(line))


class Direction(Enum):
    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3


@dataclass
class Room:
    name: str
    size: Vector2
    # From -> To -> Distance
    routes: dict[Direction, dict[Direction, int]]


@dataclass(frozen=True)
class Vector2:
    x: int
    y: int

    def __add__(self, other: Vector2) -> Vector2:
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, other: Vector2) -> Vector2:
        return Vector2(self.x * other.x, self.y * other.y)


DIRECTIONS = {
    Direction.UP: Vector2(0, -1),
    Direction.RIGHT: Vector2(1, 0),
    Direction.DOWN: Vector2(0, 1),
    Direction.LEFT: Vector2(-1, 0),
}


def main(filename: str) -> None:
    rooms = read_file(filename)

    start = time.perf_counter()
    result = solve(rooms, 8)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(roomSchematics: list[RoomSchematic], recursive_expansions: int) -> int:
    rooms: dict[str, Room] = {}
    for roomSchematic in roomSchematics:
        routes = mundane_room_routes(roomSchematic)
        rooms[roomSchematic.name] = routes

    for room in rooms.values():
        print(room.name)
        for route in room.routes:
            print(route, room.routes[route])

    return 0


def recursive_room_routes(schematic: RoomSchematic, rooms: dict[str, Room]) -> None:
    schematic_size = Vector2(len(schematic.recursive[0]), len(schematic.recursive))

    # This is getting too complicated
    # Move Room from dict[Vector2, dict[Vector2: int]] to dict[direction, dict[direction, int]]
    # Then workout the recursive rooms and hope that the four directions still work only from the center
    # Then repeat 8 times

    grid: list[list[Room]] = []
    for y in range(schematic_size.y):
        row: list[Room] = []
        for x in range(schematic_size.x):
            room_id = schematic.recursive[y][x]
            room = rooms[room_id]
            new_room = Room(
                name=room.name,
                size=room.size,
                routes=room.routes,
            )
            row.append(new_room)
        grid.append(row)


def mundane_room_routes(room: RoomSchematic) -> Room:
    size = Vector2(len(room.mundane[0]), len(room.mundane))
    up_point = Vector2(size.x // 2, 0)
    right_point = Vector2(size.x - 1, size.y // 2)
    down_point = Vector2(size.x // 2, size.y - 1)
    left_point = Vector2(0, size.y // 2)
    entry_points = {
        Direction.UP: up_point,
        Direction.RIGHT: right_point,
        Direction.DOWN: down_point,
        Direction.LEFT: left_point,
    }

    result = Room(room.name, size, {})
    result.routes[Direction.UP] = {}
    result.routes[Direction.RIGHT] = {}
    result.routes[Direction.DOWN] = {}
    result.routes[Direction.LEFT] = {}

    for entry_direction, start_point in entry_points.items():
        visited: dict[Vector2, int] = {start_point: 0}
        points: list[Vector2] = [start_point]
        while points:
            point = points.pop()

            for direction_vector in DIRECTIONS.values():
                next_point = point + direction_vector

                if out_of_bounds(next_point, size):
                    continue

                char = room.mundane[next_point.y][next_point.x]
                if char == "#":
                    continue

                distance = visited[point] + 1
                if next_point not in visited or visited[next_point] > distance:
                    visited[next_point] = distance
                    points.append(next_point)

        for end_direction, end_point in entry_points.items():
            if end_point != start_point and end_point in visited:
                result.routes[entry_direction][end_direction] = visited[end_point]
                result.routes[end_direction][entry_direction] = visited[end_point]

    return result


def out_of_bounds(point: Vector2, size: Vector2) -> bool:
    return point.x < 0 or point.y < 0 or point.x >= size.x or point.y >= size.y


def read_file(filename: str) -> list[RoomSchematic]:
    result: list[RoomSchematic] = []
    with open(filename, "r") as file:
        lines = file.readlines()
        room = ""
        reading_recursive_map = True
        recursive_map: list[list[str]] = []
        mundane_map: list[list[str]] = []
        for line in lines:
            line = line.strip()
            if line.startswith("Room"):
                if room and recursive_map and mundane_map:
                    result.append(RoomSchematic(room, recursive_map, mundane_map))
                    recursive_map = []
                    mundane_map = []

                quote = line.index('"')
                room = line[quote + 1]
                reading_recursive_map = True
            elif line and reading_recursive_map:
                recursive_map.append(list(line))
            elif line and not reading_recursive_map:
                mundane_map.append(list(line))
            elif not line and recursive_map and reading_recursive_map:
                reading_recursive_map = False

        if room and recursive_map and mundane_map:
            result.append(RoomSchematic(room, recursive_map, mundane_map))

    return result


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
