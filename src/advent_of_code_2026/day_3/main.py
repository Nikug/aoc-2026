import pathlib
import sys
import time
from dataclasses import dataclass
from typing import Literal


@dataclass
class Vector2:
    x: int
    y: int

    def __add__(self, other):
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector2(self.x - other.x, self.y - other.y)


def main(filename: str) -> None:
    grid = read_file(filename)

    start = time.perf_counter()
    # result = solve(grid)
    result = solve2(grid)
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


def solve2(grid: list[str]) -> int:
    total = 0
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            total += detect_squares_with_rotation(Vector2(x, y), grid)

    return total


def detect_squares_with_rotation(starting_point: Vector2, grid: list[str]) -> int:
    if grid[starting_point.y][starting_point.x] != "#":
        return 0

    size = Vector2(len(grid[0]), len(grid))

    total = 0
    for x in range(starting_point.x + 1, size.x):
        for y in range(starting_point.y, size.y):
            if grid[y][x] == "#":
                second_point = Vector2(x, y)
                diff = second_point - starting_point
                third_point = second_point + rotate_vector(diff, 90)

                if (
                    third_point.x >= size.x
                    or third_point.x < 0
                    or third_point.y >= size.y
                    or third_point.y < 0
                    or grid[third_point.y][third_point.x] != "#"
                ):
                    continue

                fourth_point = third_point + rotate_vector(diff, 180)

                if (
                    fourth_point.x >= size.x
                    or fourth_point.x < 0
                    or fourth_point.y >= size.y
                    or fourth_point.y < 0
                    or grid[fourth_point.y][fourth_point.x] != "#"
                ):
                    continue

                total += 1

    return total


def rotate_vector(vector: Vector2, angle: Literal[90, 180, 270]) -> Vector2:
    match angle:
        case 90:
            return Vector2(vector.y, -vector.x)
        case 180:
            return Vector2(-vector.x, -vector.y)
        case 270:
            return Vector2(-vector.y, vector.x)


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        lines = file.readlines()
        return [line.rstrip() for line in lines if len(line.rstrip()) > 0]


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
