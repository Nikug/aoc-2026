import pathlib
import sys
import time

COLORS = ["r", "o", "y", "g", "b", "v"]


def main(filename: str) -> None:
    barcodes = read_file(filename)

    start = time.perf_counter()
    result = solve(barcodes)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(barcodes: list[str]) -> int:
    total = 0
    for barcode in barcodes:
        shortest_pattern = find_shortest_repeating_pattern(barcode)
        # print(f"found pattern: {shortest_pattern} len {len(shortest_pattern)}")
        total += len(shortest_pattern)

    return total


def find_shortest_repeating_pattern(source: str) -> str:
    stack: list[str] = [""]
    while len(stack) > 0:
        current_pattern = stack.pop(0)
        next_char = source[len(current_pattern)]
        if next_char == "?":
            for color in COLORS:
                next_pattern = current_pattern + color
                if check_repeating_pattern(next_pattern, source):
                    return next_pattern
                else:
                    stack.append(next_pattern)
        else:
            next_pattern = current_pattern + next_char
            if check_repeating_pattern(next_pattern, source):
                return next_pattern
            else:
                stack.append(next_pattern)

    raise Exception("Could not find pattern!")


def check_repeating_pattern(pattern: str, target: str) -> bool:
    pattern_length = len(pattern)
    for i in range(len(target)):
        if target[i] != "?" and target[i] != pattern[i % pattern_length]:
            return False

    return True


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        lines = file.readlines()
        return [line.strip() for line in lines if line.strip()]


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
