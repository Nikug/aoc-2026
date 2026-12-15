import pathlib
import sys
import time
from dataclasses import dataclass
from heapq import heappop, heappush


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


@dataclass
class State:
    points: list[Vector2]
    move_history: list[Vector2]

    def __gt__(self, other: State) -> bool:
        return len(self.move_history) > len(other.move_history)


DIRECTIONS = [
    Vector2(0, -1),  # Up
    Vector2(1, 0),  # Right
    Vector2(0, 1),  # Down
    Vector2(-1, 0),  # Left
]


def main(filename: str) -> None:
    grids = read_file(filename)

    start = time.perf_counter()
    # result = solve(grids)
    result = solve2(grids)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve2(grids: list[list[list[str]]]) -> int:
    result = 1
    for grid in grids:
        start_points = find_points("@", grid)
        end_points = find_points("S", grid)
        costs: list[dict[Vector2, int]] = []
        for end_point in end_points:
            cost = find_path_costs_from_shelter(end_point, grid)
            costs.append(cost)
        grid_result = find_simultaneous_paths(start_points, costs, grid)
        if grid_result:
            result *= len(grid_result.move_history)
        else:
            print("no result")

    return result


def find_simultaneous_paths(
    start_points: list[Vector2],
    costs: list[dict[Vector2, int]],
    grid: list[list[str]],
) -> State | None:
    point_count = len(start_points)
    state_history: dict[str, int] = {hash_points(start_points): 0}
    start_state = State(
        points=[*start_points],
        move_history=[],
    )
    states: list[tuple[int, State]] = [(0, start_state)]

    def state_cost(state: list[Vector2]) -> int:
        """Maximum moves required to reach goal"""
        cost = 0
        for i in range(len(state)):
            new_cost = costs[i][state[i]]
            cost = max(new_cost, cost)
        return cost

    while states:
        heap_state = heappop(states)
        current_state = heap_state[1]

        for direction in DIRECTIONS:
            next_points: list[Vector2] = []
            for i in range(point_count):
                point = current_state.points[i]
                point_check = point + direction
                char = grid[point_check.y][point_check.x]
                is_valid = char != "#"
                if is_valid:
                    next_points.append(point_check)
                else:
                    next_points.append(point)

            next_hash = hash_points(next_points)
            next_moves = len(current_state.move_history) + 1
            if next_hash not in state_history or state_history[next_hash] > next_moves:
                next_state = State(
                    points=next_points,
                    move_history=current_state.move_history + [direction],
                )
                heappush(states, (next_moves + state_cost(next_points), next_state))
                state_history[next_hash] = len(next_state.move_history)
                if state_cost(next_points) == 0:
                    return next_state
    return None


def hash_points(state: list[Vector2]) -> str:
    hashes = [str(hash(point)) for point in state]
    return ",".join(hashes)


def find_path_costs_from_shelter(
    end_point: Vector2, grid: list[list[str]]
) -> dict[Vector2, int]:
    size = Vector2(len(grid[0]), len(grid))
    visited: dict[Vector2, int] = {end_point: 0}
    points: list[Vector2] = [end_point]

    while points:
        point = points.pop(0)
        current_cost = visited[point]
        for direction in DIRECTIONS:
            next_point = point + direction

            if out_of_bounds(next_point, size):
                continue

            char = grid[next_point.y][next_point.x]
            if char == "." or char == "@":
                next_cost = current_cost + 1

                if next_point not in visited or visited[next_point] > next_cost:
                    visited[next_point] = next_cost
                    points.append(next_point)

    return visited


def solve(grids: list[list[list[str]]]) -> int:
    result = 1
    for grid in grids:
        start_points = find_points("@", grid)
        grid_total = 0
        for start_point in start_points:
            shortest_path = find_path_to_shelter(start_point, grid)
            grid_total += shortest_path

        result *= grid_total

    return result


def find_points(target: str, grid: list[list[str]]) -> list[Vector2]:
    start_points: list[Vector2] = []
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            if grid[y][x] == target:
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
