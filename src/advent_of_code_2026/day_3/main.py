import pathlib
import sys
import time
from dataclasses import dataclass


@dataclass
class Vector2:
    x: int
    y: int


def main(filename: str) -> None:
    grid = read_file(filename)

    start = time.perf_counter()
    result = solve(grid)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(grid: list[str]) -> int:
    total = 0
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            total += detect_squares(Vector2(x, y), grid)

    return total


def detect_squares(starting_point: Vector2, grid: list[str]) -> int:
    if grid[starting_point.y][starting_point.x] != "#":
        return 0

    size = Vector2(len(grid[0]), len(grid))

    total = 0
    for y in range(starting_point.y + 1, size.y):
        if grid[y][starting_point.x] == "#":
            side_length = y - starting_point.y
            new_x = starting_point.x + side_length
            if new_x >= size.x:
                continue

            if grid[y][new_x] == "#" and grid[starting_point.y][new_x] == "#":
                total += 1

    return total


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        lines = file.readlines()
        return [line.rstrip() for line in lines if len(line.rstrip()) > 0]


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
