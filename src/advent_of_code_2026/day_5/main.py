import pathlib
import sys
import time


def main(filename: str) -> None:
    buttons = read_file(filename)

    start = time.perf_counter()
    # result = solve(buttons)
    result = solve2(buttons)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve(buttons: list[str]) -> int:
    possible_numbers = {0}
    most_presses = 3
    button_combinations(FancyMicrowave(0), buttons, 0, most_presses, possible_numbers)
    total = sum(possible_numbers)
    return total


def solve2(buttons: list[str]) -> int:
    sys.setrecursionlimit(10000)  # We going deep
    possible_numbers: set[int] = set()
    all_button_combinations(FancyMicrowaveWithLimits(0), buttons, possible_numbers)
    total = sum(possible_numbers)
    return total


def button_combinations(
    microwave: FancyMicrowave,
    buttons: list[str],
    current_depth: int,
    max_depth: int,
    found_numbers: set[int],
) -> None:
    if current_depth == max_depth:
        return

    for button in buttons:
        new_microwave = FancyMicrowave(microwave.value)
        new_microwave.press_button(button)
        if new_microwave.value not in found_numbers:
            found_numbers.add(new_microwave.value)
        button_combinations(
            new_microwave, buttons, current_depth + 1, max_depth, found_numbers
        )


def all_button_combinations(
    microwave: FancyMicrowaveWithLimits,
    buttons: list[str],
    found_numbers: set[int],
) -> None:
    found_numbers.add(microwave.value)

    for button in buttons:
        new_microwave = FancyMicrowaveWithLimits(microwave.value)
        new_microwave.press_button(button)
        if new_microwave.value not in found_numbers:
            all_button_combinations(new_microwave, buttons, found_numbers)


class FancyMicrowave:
    def __init__(self, start_value: int):
        self.value: int = start_value

    def press_button(self, button: str):
        match button:
            case n if n.startswith("*"):
                self.value *= int(button[1:])
            case n if n.startswith("/"):
                self.value //= int(button[1:])
            case n if "->" in n:
                start = button[0]
                end = button[3]
                self.value = int(str(self.value).replace(start, end))
            case "oct":
                octal = oct(self.value)
                self.value = int(octal[2:])
            case "bksp":
                new_value = str(self.value)[:-1]
                if new_value == "":
                    self.value = 0
                else:
                    self.value = int(new_value)
            case _:
                self.value = int(str(self.value) + button)


class FancyMicrowaveWithLimits:
    def __init__(self, start_value: int):
        self.value: int = start_value

    def press_button(self, button: str):
        match button:
            case n if n.startswith("*"):
                new_value = self.value * int(button[1:])
                if new_value > 9999:
                    return
                self.value = new_value
            case n if n.startswith("/"):
                self.value //= int(button[1:])
            case n if "->" in n:
                start = button[0]
                end = button[3]
                self.value = int(str(self.value).replace(start, end))
            case "oct":
                octal = oct(self.value)
                new_value = int(octal[2:])
                if new_value > 9999:
                    return
                self.value = new_value
            case "bksp":
                new_value = str(self.value)[:-1]
                if new_value == "":
                    self.value = 0
                else:
                    self.value = int(new_value)
            case _:
                new_value = int(str(self.value) + button)
                if new_value > 9999:
                    return
                self.value = new_value


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        first_line = file.readlines()[0]
        buttons = first_line.strip().replace("[", "").replace("]", "").split(" ")
        return buttons


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
