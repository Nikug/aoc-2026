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

    def __hash__(self) -> int:
        return self.x * 100000 + self.y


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
    "#": [],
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
    result = solve3(lines)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve3(lines: list[str]) -> int:
    sys.setrecursionlimit(10000)
    grid: list[list[str]] = []
    for line in lines:
        grid.append([*line])

    filled_grid = fill_known_points(grid)
    pockets = find_pockets(filled_grid)

    grid_size = Vector2(len(filled_grid[0]), len(filled_grid))
    # print_grid(filled_grid, {}, grid_size)
    total_solutions = 1
    pocket_solutions = []
    for pocket in pockets:
        solutions = fill_pocket(pocket, filled_grid, grid_size)
        filtered_solutions = [
            solution
            for solution in solutions
            if validate_pocket_solution(grid, solution)
        ]

        if len(solutions) == 1:
            for point, char in solutions[0].items():
                grid[point.y][point.x] = char
        else:
            pocket_solutions.append(filtered_solutions)
            total_solutions *= len(filtered_solutions)

    pocket_solutions.sort(key=lambda value: len(value), reverse=False)
    # print(f"total solutions {total_solutions}")
    # print(f"solution counts {[len(s) for s in pocket_solutions]}")

    result = find_pocket_arrangement(grid, pocket_solutions)
    if result:
        print_grid(filled_grid, result, grid_size)
        for key, value in result.items():
            filled_grid[key.y][key.x] = value
        return calculate_grid_cost(filled_grid)

    return 0


def validate_pocket_solution(
    grid: list[list[str]], solution: dict[Vector2, str]
) -> bool:
    for point in solution:
        [found_loop, _] = find_loop(point, grid, solution)
        if found_loop:
            return False

    return True


def find_pocket_arrangement(
    grid: list[list[str]], pocket_solutions: list[list[dict[Vector2, str]]]
) -> dict[Vector2, str] | None:
    filled_grid_size = 0
    for y in range(len(grid)):
        for x in range(len(grid[0])):
            if grid[y][x] != "#":
                filled_grid_size += 1

    result = try_pocket_arrangement(grid, pocket_solutions, 0, {}, filled_grid_size)
    return result


total_tries = 0


def try_pocket_arrangement(
    grid: list[list[str]],
    pocket_solutions: list[list[dict[Vector2, str]]],
    index: int,
    points: dict[Vector2, str],
    full_loop_size: int,
) -> dict[Vector2, str] | None:
    global total_tries
    for i in range(len(pocket_solutions[index])):
        total_tries += 1
        if total_tries % 1000 == 0:
            print(f"Tries: {total_tries}")
        # print(f"{index}: {i}/{len(pocket_solutions[index])}")

        solution = pocket_solutions[index][i]
        new_points = points | solution
        [found_loop, loop_points] = find_loop(Vector2(0, 0), grid, new_points)

        if found_loop and len(loop_points) == full_loop_size:
            print("found solution")
            return new_points

        if found_loop and False:
            print()
            for y in range(len(grid)):
                row = ""
                for x in range(len(grid[0])):
                    p = Vector2(x, y)
                    if p in loop_points:
                        row += grid[y][x]
                    elif grid[y][x] == "#":
                        row += "#"
                    else:
                        row += "."
                print(row)
            print()

        if not found_loop:
            result = try_pocket_arrangement(
                grid,
                pocket_solutions,
                index + 1,
                new_points,
                full_loop_size,
            )
            if result:
                return result

    return None


def solve2(lines: list[str]) -> int:
    sys.setrecursionlimit(10000)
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
    # - Check that no small closed loop is created from the new character
    # Place next character

    # Instead of copying the whole full grid, have a dictionary for placed characters
    # dict[Vector2, str]
    # Then, only the dictionary needs to be copied when recursing
    # Get values from grid or dict with a helper

    points: dict[Vector2, str] = {}
    size = Vector2(len(grid[0]), len(grid))
    unobstructed_points = 0
    for y in range(size.y):
        for x in range(size.x):
            char = filled_grid[y][x]
            if char == ".":
                points[Vector2(x, y)] = char
            if char != "#":
                unobstructed_points += 1

    filled_points = fill_grid(filled_grid, points, size, unobstructed_points)
    if filled_points:
        # print_grid(filled_grid, filled_points, size)
        for key, value in filled_points.items():
            filled_grid[key.y][key.x] = value
        return calculate_grid_cost(filled_grid)

    return 0


def fill_grid(
    grid: list[list[str]], points: dict[Vector2, str], size: Vector2, loop_length: int
) -> dict[Vector2, str] | None:
    next_point = next((key for key, value in points.items() if value == "."), None)

    if next_point == None:
        return points

    must_have_connections: list[bool] = []
    can_have_connections: list[bool] = []
    for direction in DIRECTIONS:
        surrounding_point = next_point + direction
        if out_of_bounds(surrounding_point, size):
            must_have_connections.append(False)
            can_have_connections.append(False)
            continue

        surrounding_char = get_char(surrounding_point, grid, points)
        if surrounding_char == ".":
            must_have_connections.append(False)
            can_have_connections.append(True)
            continue
        if flip(direction) in CONNECTIONS[surrounding_char]:
            must_have_connections.append(True)
            can_have_connections.append(False)
            continue
        else:
            must_have_connections.append(False)
            can_have_connections.append(False)
            continue

    possible_chars: list[str] = []
    match must_have_connections:
        case [False, False, False, False]:  # Any
            match can_have_connections:
                case [True, True, False, False]:  # Up and right
                    possible_chars.append("L")
                case [True, False, True, False]:  # Up and down
                    possible_chars.append("|")
                case [True, False, False, True]:  # Up and left
                    possible_chars.append("J")
                case [False, True, True, False]:  # Right and down
                    possible_chars.append("F")
                case [False, True, False, True]:  # Right and Left
                    possible_chars.append("-")
                case [False, False, True, True]:  # Left and down
                    possible_chars.append("7")
                case [True, True, True, False]:  # Up, right, down
                    possible_chars.append("L")
                    possible_chars.append("|")
                    possible_chars.append("F")
                case [True, True, False, True]:  # Up, right, left
                    possible_chars.append("L")
                    possible_chars.append("-")
                    possible_chars.append("J")
                case [True, False, True, True]:  # Up, down, left
                    possible_chars.append("J")
                    possible_chars.append("|")
                    possible_chars.append("7")
                case [False, True, True, True]:  # Right, down, left
                    possible_chars.append("F")
                    possible_chars.append("-")
                    possible_chars.append("7")
                case [True, True, True, True]:  # Any
                    possible_chars.append("J")
                    possible_chars.append("|")
                    possible_chars.append("L")
                    possible_chars.append("F")
                    possible_chars.append("-")
                    possible_chars.append("7")
        case [True, False, False, False]:  # Up
            match can_have_connections:
                case [False, True, False, False]:  # Right
                    possible_chars.append("L")
                case [False, False, True, False]:  # Down
                    possible_chars.append("|")
                case [False, False, False, True]:  # Left
                    possible_chars.append("J")
                case [False, True, True, False]:  # Right, down
                    possible_chars.append("L")
                    possible_chars.append("|")
                case [False, True, False, True]:  # Right, left
                    possible_chars.append("L")
                    possible_chars.append("J")
                case [False, False, True, True]:  # Down, left
                    possible_chars.append("|")
                    possible_chars.append("J")
                case [False, True, True, True]:  # Right, down, left
                    possible_chars.append("L")
                    possible_chars.append("|")
                    possible_chars.append("J")
        case [False, True, False, False]:  # Right
            match can_have_connections:
                case [True, False, False, False]:  # Up
                    possible_chars.append("L")
                case [False, False, True, False]:  # Down
                    possible_chars.append("F")
                case [False, False, False, True]:  # Left
                    possible_chars.append("-")
                case [True, False, True, False]:  # Up, down
                    possible_chars.append("L")
                    possible_chars.append("F")
                case [True, False, False, True]:  # Up, left
                    possible_chars.append("L")
                    possible_chars.append("-")
                case [False, False, True, True]:  # Down, left
                    possible_chars.append("F")
                    possible_chars.append("-")
                case [True, False, True, True]:  # Up, down, left
                    possible_chars.append("L")
                    possible_chars.append("F")
                    possible_chars.append("-")
        case [False, False, True, False]:  # Down
            match can_have_connections:
                case [True, False, False, False]:  # Up
                    possible_chars.append("|")
                case [False, True, False, False]:  # Right
                    possible_chars.append("F")
                case [False, False, False, True]:  # Left
                    possible_chars.append("7")
                case [True, True, False, False]:  # Up, right
                    possible_chars.append("|")
                    possible_chars.append("F")
                case [True, False, False, True]:  # Up, left
                    possible_chars.append("7")
                    possible_chars.append("|")
                case [False, True, False, True]:  # Right, left
                    possible_chars.append("F")
                    possible_chars.append("7")
                case [True, True, False, True]:  # Up, right, left
                    possible_chars.append("F")
                    possible_chars.append("|")
                    possible_chars.append("7")
        case [False, False, False, True]:  # Left
            match can_have_connections:
                case [True, False, False, False]:  # Up
                    possible_chars.append("J")
                case [False, True, False, False]:  # Right
                    possible_chars.append("-")
                case [False, False, True, False]:  # Down
                    possible_chars.append("7")
                case [True, True, False, False]:  # Up, right
                    possible_chars.append("J")
                    possible_chars.append("-")
                case [True, False, True, False]:  # Up, down
                    possible_chars.append("J")
                    possible_chars.append("7")
                case [False, True, True, False]:  # Right, down
                    possible_chars.append("-")
                    possible_chars.append("7")
                case [True, True, True, False]:  # Up, right, down
                    possible_chars.append("J")
                    possible_chars.append("-")
                    possible_chars.append("7")
        case [True, True, False, False]:  # Up and right
            possible_chars.append("L")
        case [True, False, True, False]:  # Up and down
            possible_chars.append("|")
        case [True, False, False, True]:  # Up and left
            possible_chars.append("J")
        case [False, True, True, False]:  # Right and down
            possible_chars.append("F")
        case [False, True, False, True]:  # Right and Left
            possible_chars.append("-")
        case [False, False, True, True]:  # Left and down
            possible_chars.append("7")

    for possible_char in possible_chars:
        points_copy = {**points}
        points_copy[next_point] = possible_char
        [found_loop, loop] = find_loop(next_point, grid, points_copy)

        if found_loop and len(loop) == loop_length:
            return points_copy
        elif not found_loop:
            result = fill_grid(grid, points_copy, size, loop_length)
            if result:
                return result
            else:
                continue

    return None


def fill_sub_grid(
    grid: list[list[str]],
    remaining_points: list[Vector2],
    points: dict[Vector2, str],
    size: Vector2,
    results: list[dict[Vector2, str]],
) -> None:
    point = remaining_points.pop(0)

    must_have_connections: list[bool] = []
    can_have_connections: list[bool] = []
    for direction in DIRECTIONS:
        surrounding_point = point + direction
        if out_of_bounds(surrounding_point, size):
            must_have_connections.append(False)
            can_have_connections.append(False)
            continue

        surrounding_char = get_char(surrounding_point, grid, points)
        if surrounding_char == ".":
            must_have_connections.append(False)
            can_have_connections.append(True)
            continue
        if flip(direction) in CONNECTIONS[surrounding_char]:
            must_have_connections.append(True)
            can_have_connections.append(False)
            continue
        else:
            must_have_connections.append(False)
            can_have_connections.append(False)
            continue

    possible_chars: list[str] = []
    match must_have_connections:
        case [False, False, False, False]:  # Any
            match can_have_connections:
                case [True, True, False, False]:  # Up and right
                    possible_chars.append("L")
                case [True, False, True, False]:  # Up and down
                    possible_chars.append("|")
                case [True, False, False, True]:  # Up and left
                    possible_chars.append("J")
                case [False, True, True, False]:  # Right and down
                    possible_chars.append("F")
                case [False, True, False, True]:  # Right and Left
                    possible_chars.append("-")
                case [False, False, True, True]:  # Left and down
                    possible_chars.append("7")
                case [True, True, True, False]:  # Up, right, down
                    possible_chars.append("L")
                    possible_chars.append("|")
                    possible_chars.append("F")
                case [True, True, False, True]:  # Up, right, left
                    possible_chars.append("L")
                    possible_chars.append("-")
                    possible_chars.append("J")
                case [True, False, True, True]:  # Up, down, left
                    possible_chars.append("J")
                    possible_chars.append("|")
                    possible_chars.append("7")
                case [False, True, True, True]:  # Right, down, left
                    possible_chars.append("F")
                    possible_chars.append("-")
                    possible_chars.append("7")
                case [True, True, True, True]:  # Any
                    possible_chars.append("J")
                    possible_chars.append("|")
                    possible_chars.append("L")
                    possible_chars.append("F")
                    possible_chars.append("-")
                    possible_chars.append("7")
        case [True, False, False, False]:  # Up
            match can_have_connections:
                case [False, True, False, False]:  # Right
                    possible_chars.append("L")
                case [False, False, True, False]:  # Down
                    possible_chars.append("|")
                case [False, False, False, True]:  # Left
                    possible_chars.append("J")
                case [False, True, True, False]:  # Right, down
                    possible_chars.append("L")
                    possible_chars.append("|")
                case [False, True, False, True]:  # Right, left
                    possible_chars.append("L")
                    possible_chars.append("J")
                case [False, False, True, True]:  # Down, left
                    possible_chars.append("|")
                    possible_chars.append("J")
                case [False, True, True, True]:  # Right, down, left
                    possible_chars.append("L")
                    possible_chars.append("|")
                    possible_chars.append("J")
        case [False, True, False, False]:  # Right
            match can_have_connections:
                case [True, False, False, False]:  # Up
                    possible_chars.append("L")
                case [False, False, True, False]:  # Down
                    possible_chars.append("F")
                case [False, False, False, True]:  # Left
                    possible_chars.append("-")
                case [True, False, True, False]:  # Up, down
                    possible_chars.append("L")
                    possible_chars.append("F")
                case [True, False, False, True]:  # Up, left
                    possible_chars.append("L")
                    possible_chars.append("-")
                case [False, False, True, True]:  # Down, left
                    possible_chars.append("F")
                    possible_chars.append("-")
                case [True, False, True, True]:  # Up, down, left
                    possible_chars.append("L")
                    possible_chars.append("F")
                    possible_chars.append("-")
        case [False, False, True, False]:  # Down
            match can_have_connections:
                case [True, False, False, False]:  # Up
                    possible_chars.append("|")
                case [False, True, False, False]:  # Right
                    possible_chars.append("F")
                case [False, False, False, True]:  # Left
                    possible_chars.append("7")
                case [True, True, False, False]:  # Up, right
                    possible_chars.append("|")
                    possible_chars.append("F")
                case [True, False, False, True]:  # Up, left
                    possible_chars.append("7")
                    possible_chars.append("|")
                case [False, True, False, True]:  # Right, left
                    possible_chars.append("F")
                    possible_chars.append("7")
                case [True, True, False, True]:  # Up, right, left
                    possible_chars.append("F")
                    possible_chars.append("|")
                    possible_chars.append("7")
        case [False, False, False, True]:  # Left
            match can_have_connections:
                case [True, False, False, False]:  # Up
                    possible_chars.append("J")
                case [False, True, False, False]:  # Right
                    possible_chars.append("-")
                case [False, False, True, False]:  # Down
                    possible_chars.append("7")
                case [True, True, False, False]:  # Up, right
                    possible_chars.append("J")
                    possible_chars.append("-")
                case [True, False, True, False]:  # Up, down
                    possible_chars.append("J")
                    possible_chars.append("7")
                case [False, True, True, False]:  # Right, down
                    possible_chars.append("-")
                    possible_chars.append("7")
                case [True, True, True, False]:  # Up, right, down
                    possible_chars.append("J")
                    possible_chars.append("-")
                    possible_chars.append("7")
        case [True, True, False, False]:  # Up and right
            possible_chars.append("L")
        case [True, False, True, False]:  # Up and down
            possible_chars.append("|")
        case [True, False, False, True]:  # Up and left
            possible_chars.append("J")
        case [False, True, True, False]:  # Right and down
            possible_chars.append("F")
        case [False, True, False, True]:  # Right and Left
            possible_chars.append("-")
        case [False, False, True, True]:  # Left and down
            possible_chars.append("7")

    for possible_char in possible_chars:
        points_copy = {**points}
        points_copy[point] = possible_char

        if len(remaining_points) == 0:
            results.append(points_copy)
        else:
            fill_sub_grid(grid, [*remaining_points], points_copy, size, results)


def copy_part_of_grid(
    grid: list[list[str]], min: Vector2, max: Vector2
) -> list[list[str]]:
    new_grid: list[list[str]] = []
    for y in range(min.y, max.y):
        row: list[str] = []
        for x in range(min.x, max.x):
            row.append(grid[y][x])
        new_grid.append(row)
    return new_grid


def copy_grid(grid: list[list[str]]) -> list[list[str]]:
    new_grid: list[list[str]] = []
    for y in range(len(grid)):
        row: list[str] = []
        for x in range(len(grid[0])):
            row.append(grid[y][x])
        new_grid.append(row)
    return new_grid


def fill_pocket(
    pocket: set[Vector2], grid: list[list[str]], size: Vector2
) -> list[dict[Vector2, str]]:
    min_x = min([point.x for point in pocket])
    max_x = max([point.x for point in pocket])
    min_y = min([point.y for point in pocket])
    max_y = max([point.y for point in pocket])
    min_x = max([0, min_x - 1])
    max_x = min([size.x, max_x + 2])
    min_y = max([0, min_y - 1])
    max_y = min([size.y, max_y + 2])

    sub_grid = copy_part_of_grid(grid, Vector2(min_x, min_y), Vector2(max_x, max_y))
    sub_grid_size = Vector2(len(sub_grid[0]), len(sub_grid))

    offset_vector = Vector2(min_x, min_y)

    # Offset points to be local to the sub grid
    sub_grid_pocket = [point - offset_vector for point in pocket]

    results: list[dict[Vector2, str]] = []
    points: dict[Vector2, str] = {}
    for point in sub_grid_pocket:
        points[point] = "."
    fill_sub_grid(sub_grid, sub_grid_pocket, points, sub_grid_size, results)

    # Offset points back to global grid
    new_results: list[dict[Vector2, str]] = []
    for result in results:
        new_points: dict[Vector2, str] = {}
        for key, value in result.items():
            new_points[key + offset_vector] = value
        new_results.append(new_points)

    return new_results


def find_pockets(grid: list[list[str]]) -> list[set[Vector2]]:
    size = Vector2(len(grid[0]), len(grid))

    all_visited_dots: set[Vector2] = set()
    pockets: list[set[Vector2]] = []
    for y in range(size.y):
        for x in range(size.x):
            char = grid[y][x]
            point = Vector2(x, y)
            if char == "." and point not in all_visited_dots:
                pocket_visited_dots: set[Vector2] = {point}
                all_visited_dots.add(point)
                points_to_check: list[Vector2] = [point]
                while points_to_check:
                    point = points_to_check.pop(0)
                    for direction in DIRECTIONS:
                        next_point = point + direction
                        if out_of_bounds(next_point, size):
                            continue
                        if (
                            grid[next_point.y][next_point.x] == "."
                            and next_point not in pocket_visited_dots
                        ):
                            pocket_visited_dots.add(next_point)
                            all_visited_dots.add(next_point)
                            points_to_check.append(next_point)
                pockets.append(pocket_visited_dots)

    return pockets


def print_grid(
    grid: list[list[str]], points: dict[Vector2, str], size: Vector2
) -> None:
    for y in range(size.y):
        row = ""
        for x in range(size.x):
            row += get_char(Vector2(x, y), grid, points)
        print(row)


def find_loop(
    start: Vector2, grid: list[list[str]], points: dict[Vector2, str]
) -> tuple[bool, list[Vector2]]:
    """Returns whether loop was found and all points in the loop."""
    size = Vector2(len(grid[0]), len(grid))

    # Visited point and where it was visited from
    visited: dict[Vector2, Vector2] = {start: start}
    points_to_check: list[Vector2] = [start]

    while points_to_check:
        point = points_to_check.pop(0)
        char = get_char(point, grid, points)
        connections = CONNECTIONS[char]
        for connection in connections:
            next_point = point + connection
            if visited[point] == next_point:
                continue

            if out_of_bounds(next_point, size):
                continue

            if next_point in visited:
                return (True, [*visited.keys()])

            next_char = get_char(next_point, grid, points)
            if next_char == ".":
                continue

            next_connections = CONNECTIONS[next_char]
            if flip(connection) in next_connections:
                points_to_check.append(next_point)
                visited[next_point] = point

    return (False, [*visited.keys()])


def get_char(point: Vector2, grid: list[list[str]], points: dict[Vector2, str]) -> str:
    return points.get(point, None) or grid[point.y][point.x]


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
