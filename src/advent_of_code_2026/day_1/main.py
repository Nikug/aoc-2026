import pathlib
import sys
from functools import reduce


def main(filename: str) -> None:
    numbers = read_input(filename)
    result = solve1(numbers)

    print(f"result: {result}")


def solve1(numbers: list[int]) -> int:
    numbers_dict: dict[int, int] = {}
    for number in numbers:
        current = numbers_dict.get(number, 0)
        numbers_dict[number] = current + 1

    items = [*numbers_dict.items()]
    items.sort(reverse=True, key=lambda keyValue: keyValue[1])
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
