import pathlib
import sys
import time
from dataclasses import dataclass


@dataclass
class Vector2:
    x: int
    y: int

    def __add__(self, other: Vector2) -> Vector2:
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        return Vector2(self.x - other.x, self.y - other.y)


DIRECTIONS = [
    Vector2(0, -1),  # Up
    Vector2(1, 0),  # Right
    Vector2(0, 1),  # Down
    Vector2(-1, 0),  # Left
]

CONNECTIONS = {
    "|": [Vector2(0, -1), Vector2(0, 1)],  # Up and down
    "-": [Vector2(-1, 0), Vector2(1, 0)],  # Left and right
    "F": [Vector2(0, 1), Vector2(1, 0)],  # Down and right
    "7": [Vector2(0, 1), Vector2(-1, 0)],  # Down and left
    "L": [Vector2(0, -1), Vector2(1, 0)],  # Up and right
    "J": [Vector2(0, -1), Vector2(-1, 0)],  # Up and left
    ".": [*DIRECTIONS],  # All directions
}

COSTS = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def main(filename: str) -> None:
    lines = read_file(filename)

    start = time.perf_counter()
    # result = solve(lines)
    result = solve2(lines)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve2(lines: list[str]) -> int:
    grid: list[list[str]] = []
    for line in lines:
        grid.append([*line])

    filled_grid = fill_known_points(grid)

    # There are not that many points that need to be filled at this point
    # Two checks that can be done
    # - If a smaller closed loop than whole grid exists, arrangement is invalid
    # - If any "." does not have a valid replacement

    # Depth-first search with backing
    # Place one of allowed characters
    # - Check that all neighbouring characters are still valid
    # - Check that no small closed loop is created from the new character
    # Place next character

    # Instead of copying the whole full grid, have a dictionary for placed characters
    # dict[Vector2, str]
    # Then, only the dictionary needs to be copied when recursing
    # Get values from grid or dict with a helper

    for line in filled_grid:
        print("".join(line))

    return 0


def solve(lines: list[str]) -> int:
    grid: list[list[str]] = []
    for line in lines:
        grid.append([*line])

    filled_grid = fill_known_points(grid)

    # for line in filled_grid:
    #     print("".join(line))

    cost = calculate_grid_cost(filled_grid)
    return cost


def fill_known_points(grid: list[list[str]]) -> list[list[str]]:
    size = Vector2(len(grid[0]), len(grid))

    while True:
        changes = False
        for y in range(size.y):
            for x in range(size.x):
                point = Vector2(x, y)
                char = grid[y][x]
                if char != ".":
                    continue

                connections: list[bool] = []
                for direction in DIRECTIONS:
                    next_point = point + direction
                    if out_of_bounds(next_point, size):
                        connections.append(False)
                        continue

                    next_char = grid[next_point.y][next_point.x]
                    if next_char == "#":
                        connections.append(False)
                        continue

                    next_connections = CONNECTIONS[next_char]
                    if flip(direction) in next_connections:
                        connections.append(True)
                    else:
                        connections.append(False)

                # If there are more than 2 connections, remove "." connections
                # "." connections are only allowed in cases that have a single solution
                if sum(connections) > 2:
                    new_connections = []
                    for i in range(len(connections)):
                        if connections[i]:
                            next_point = point + DIRECTIONS[i]
                            next_char = grid[next_point.y][next_point.x]
                            new_connections.append(next_char != ".")
                        else:
                            new_connections.append(connections[i])
                    connections = new_connections

                match connections:
                    case [True, True, False, False]:  # Up and right
                        grid[y][x] = "L"
                        changes = True
                    case [True, False, True, False]:  # Up and down
                        grid[y][x] = "|"
                        changes = True
                    case [True, False, False, True]:  # Up and left
                        grid[y][x] = "J"
                        changes = True
                    case [False, True, True, False]:  # Right and down
                        grid[y][x] = "F"
                        changes = True
                    case [False, True, False, True]:  # Right and Left
                        grid[y][x] = "-"
                        changes = True
                    case [False, False, True, True]:  # Left and down
                        grid[y][x] = "7"
                        changes = True

        if not changes:
            break

    return grid


def calculate_grid_cost(grid: list[list[str]]) -> int:
    cost = 0
    size = Vector2(len(grid[0]), len(grid))
    for y in range(size.y):
        for x in range(size.x):
            char = grid[y][x]
            if char in COSTS:
                cost += COSTS[char] * (1 + y + x * 1000)

    return cost


def flip(vector: Vector2) -> Vector2:
    return Vector2(-vector.x, -vector.y)


def out_of_bounds(point: Vector2, size: Vector2) -> bool:
    return point.x < 0 or point.y < 0 or point.x >= size.x or point.y >= size.y


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        lines = file.readlines()
        return [line.strip() for line in lines if line.strip()]


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
