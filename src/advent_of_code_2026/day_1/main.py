import pathlib
import sys
import time
from functools import reduce


def main(filename: str) -> None:
    numbers = read_input(filename)

    start = time.perf_counter()
    # First part
    # result = solve(numbers, True)

    # Second part
    result = solve(numbers, False)

    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(numbers: list[int], solve_most_common: bool) -> int:
    numbers_dict: dict[int, int] = {}
    for number in numbers:
        current = numbers_dict.get(number, 0)
        numbers_dict[number] = current + 1

    items = [*numbers_dict.items()]
    items.sort(reverse=solve_most_common, key=lambda keyValue: keyValue[1])
    most_common = [keyValue[0] for keyValue in items[:3]]
    result = reduce(lambda total, current: total * current, most_common)

    return result


def read_input(filename: str) -> list[int]:
    with open(filename, "r") as file:
        lines = file.readlines()
        result = [int(line) for line in lines]
        return result


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
