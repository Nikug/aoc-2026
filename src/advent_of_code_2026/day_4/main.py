import pathlib
import sys
import time

COLORS = ["r", "o", "y", "g", "b", "v"]


def main(filename: str) -> None:
    barcodes = read_file(filename)

    start = time.perf_counter()
    # result = solve(barcodes)
    result = solve2(barcodes)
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


def solve2(barcodes: list[str]) -> int:
    large_barcode = "".join(barcodes)

    # This solution relies on huge assumption that we don't have to check ? colors at all.
    # When the colors that are explicitly given in the input create a repeating pattern (ignoring all ?),
    # we have a working solution. Worked for my input, not sure if works in all cases.
    # The first char in input is ?, which gives the result of 1, so start with 3
    for i in range(3, len(large_barcode)):
        if check_repeating_pattern2(large_barcode[:i], large_barcode):
            return i

    return 0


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


def check_repeating_pattern2(pattern: str, target: str) -> bool:
    pattern_length = len(pattern)
    for i in range(len(target)):
        if pattern[i % pattern_length] == "?" or target[i] == "?":
            continue
        if target[i] != pattern[i % pattern_length]:
            return False

    return True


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
