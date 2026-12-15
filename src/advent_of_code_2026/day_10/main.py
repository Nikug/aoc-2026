from dataclasses import dataclass
import pathlib
import sys
import time


@dataclass
class Vector2:
    x: int
    y: int

    def __add__(self, other: Vector2) -> Vector2:
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        return Vector2(self.x - other.x, self.y - other.y)

    def __hash__(self) -> int:
        return self.x * 100000 + self.y


DIRECTIONS = [
    Vector2(0, -1),  # Up
    Vector2(1, 0),  # Right
    Vector2(0, 1),  # Down
    Vector2(-1, 0),  # Left
]


def main(filename: str) -> None:
    grids = read_file(filename)

    start = time.perf_counter()
    result = solve(grids)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(grids: list[list[list[str]]]) -> int:
    result = 1
    for grid in grids:
        start_points = find_start_points(grid)
        grid_total = 0
        for start_point in start_points:
            shortest_path = find_path_to_shelter(start_point, grid)
            grid_total += shortest_path

        result *= grid_total

    return result


def find_start_points(grid: list[list[str]]) -> list[Vector2]:
    start_points: list[Vector2] = []
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            if grid[y][x] == "@":
                start_points.append(Vector2(x, y))

    return start_points


def find_path_to_shelter(start_point: Vector2, grid: list[list[str]]) -> int:
    size = Vector2(len(grid[0]), len(grid))
    visited: dict[Vector2, int] = {start_point: 0}
    points: list[Vector2] = [start_point]
    end_point: Vector2 = Vector2(0, 0)

    while points:
        point = points.pop(0)
        current_cost = visited[point]
        for direction in DIRECTIONS:
            next_point = point + direction

            if out_of_bounds(next_point, size):
                continue

            char = grid[next_point.y][next_point.x]
            if char == "." or char == "S":
                next_cost = current_cost + 1

                if char == "S":
                    end_point = next_point

                if next_point not in visited or visited[next_point] > next_cost:
                    visited[next_point] = next_cost
                    points.append(next_point)

    distance = visited[end_point]
    return distance


def out_of_bounds(point: Vector2, size: Vector2) -> bool:
    return point.x < 0 or point.y < 0 or point.x >= size.x or point.y >= size.y


def print_grid(grid: list[list[str]]) -> None:
    for y in range(len(grid)):
        row = "".join(grid[y])
        print(row)


def read_file(filename: str) -> list[list[list[str]]]:
    result = []
    grid_index = 0
    current_grid = []
    with open(filename, "r") as file:
        lines = file.readlines()
        for line in lines:
            clean_line = line.strip()
            if clean_line:
                row = list(clean_line)
                current_grid.append(row)
            else:
                grid_index += 1
                result.append(current_grid)
                current_grid = []

    return result


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
