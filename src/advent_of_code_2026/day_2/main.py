import pathlib
import sys
import time


def main(filename: str) -> None:
    robot_program = read_input(filename)

    start = time.perf_counter()
    # result = solve("r" + robot_program)
    result = solve2(robot_program)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(program: str) -> int:
    waypoint_pattern = "roygbv"
    lookup = build_lookup(waypoint_pattern)

    total = 0
    for i in range(len(program) - 1):
        start = program[i]
        end = program[i + 1]
        total += lookup[start][end]

    return total


def solve2(program: str) -> int:
    waypoint_pattern = "roygbv"
    lookup = build_lookup(waypoint_pattern)

    color_counts: dict[str, int] = {}
    for char in program:
        count = color_counts.get(char, 0)
        color_counts[char] = count + 1

    total = 0
    current_char = "r"
    while sum(color_counts.values()) > 0:
        distances = [*lookup[current_char].items()]
        distances.sort(reverse=True, key=lambda kv: kv[1])
        for distance in distances:
            waypoint, steps = distance
            if color_counts.get(waypoint, 0) > 0:
                if current_char == waypoint:
                    total += color_counts[waypoint] * steps
                    color_counts[waypoint] = 0
                    break
                else:
                    total += steps
                    color_counts[waypoint] -= 1
                    current_char = waypoint
                    break

    return total


def build_lookup(pattern: str) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = {}

    for i in range(len(pattern)):
        start = pattern[i]
        current_dict = result.get(start, {})

        for j in range(len(pattern)):
            end = pattern[j]

            if i == j:
                current_dict[end] = len(pattern)
            elif i < j:
                current_dict[end] = j - i
            else:
                current_dict[end] = len(pattern) - i + j

        result[start] = current_dict

    return result


def read_input(filename: str) -> str:
    with open(filename, "r") as file:
        content = file.read().rstrip()
        return content


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
