import pathlib
import sys
import time
from dataclasses import dataclass
from typing import Literal, cast


@dataclass
class Instruction:
    operation: Literal["+", "-"]
    condition: Literal[">", "<"] | None
    value: int
    condition_value: int | None


@dataclass
class Range:
    min: int
    max: int
    count: int


MIN_VALUE = int(-10e15)
MAX_VALUE = int(10e15)


class Software:
    def __init__(self, start_value: int):
        self.acc = start_value

    def run(self, instruction: Instruction):
        match instruction.condition:
            case ">":
                if self.acc <= cast(int, instruction.condition_value):
                    return
            case "<":
                if self.acc >= cast(int, instruction.condition_value):
                    return

        match instruction.operation:
            case "+":
                self.acc += instruction.value
            case "-":
                self.acc = instruction.value - self.acc


def main(filename: str) -> None:
    lines = read_file(filename)

    start = time.perf_counter()
    # result = solve(lines)
    result = solve2(lines)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve2(lines: list[str]) -> int:
    instructions = parse_instructions(lines)

    # All values in a range behave the same for all instructions
    ranges = create_ranges(instructions)

    start_range = next(r for r in ranges if r.min <= 2026 <= r.max)
    start_range.count = 1
    ranges_to_check: list[Range] = [start_range]

    instructions.reverse()
    for i in range(len(instructions)):
        instruction = instructions[i]

        new_ranges_to_check: list[Range] = []

        print(ranges_to_check)
        for r in ranges_to_check:
            new_value = apply_operation(r.min, instruction)
            if instruction.condition and instruction.condition_value is not None:
                match instruction.condition:
                    case ">":
                        if new_value > instruction.condition_value:
                            add_to_range(new_value, new_ranges_to_check, ranges)
                        if r.min <= instruction.condition_value:
                            add_to_range(r.min, new_ranges_to_check, ranges)
                    case "<":
                        if new_value < instruction.condition_value:
                            add_to_range(new_value, new_ranges_to_check, ranges)
                        if r.min >= instruction.condition_value:
                            add_to_range(r.min, new_ranges_to_check, ranges)
            else:
                add_to_range(new_value, new_ranges_to_check, ranges)

        ranges_to_check = new_ranges_to_check

    for r in ranges_to_check:
        print(r)

    return 0

    ranges_to_check: list[int] = [2026]
    for i in range(len(instructions)):
        instruction = instructions[i]
        print(
            f"{i}/{len(instructions)}, {len(ranges_to_check)}, {len(set(ranges_to_check))}"
        )
        print(ranges_to_check)
        new_ids: list[int] = []
        for id in ranges_to_check:
            new_id = apply_operation(id, instruction)
            if instruction.condition and instruction.condition_value is not None:
                match instruction.condition:
                    case ">":
                        if new_id > instruction.condition_value:
                            new_ids.append(new_id)
                        if id <= instruction.condition_value:
                            new_ids.append(id)
                    case "<":
                        if new_id < instruction.condition_value:
                            new_ids.append(new_id)
                        if id >= instruction.condition_value:
                            new_ids.append(id)
            else:
                new_ids.append(new_id)
        ranges_to_check = new_ids

    return len(ranges_to_check)


def add_to_range(
    value: int, current_ranges: list[Range], all_ranges: list[Range]
) -> None:
    existing_range = next(
        (r for r in current_ranges if r.min <= value <= r.max),
        None,
    )
    if existing_range:
        existing_range.count += 1
    else:
        first_time_range = next(r for r in all_ranges if r.min <= value <= r.max)
        current_ranges.append(
            Range(
                min=first_time_range.min,
                max=first_time_range.max,
                count=1,
            )
        )


def apply_operation(value: int, instruction: Instruction) -> int:
    match instruction.operation:
        case "+":
            return value - instruction.value
        case "-":
            return instruction.value - value


def create_ranges(instructions: list[Instruction]) -> list[Range]:
    ranges: list[Range] = [Range(min=MIN_VALUE, max=MAX_VALUE, count=0)]
    for instruction in instructions:
        if not instruction.condition or instruction.condition_value == None:
            continue

        split = instruction.condition_value
        new_ranges: list[Range] = []
        for range in ranges:
            if split > range.min and split < range.max:
                new_ranges.append(Range(min=range.min, max=split, count=0))
                new_ranges.append(Range(min=split + 1, max=range.max, count=0))
            else:
                new_ranges.append(range)
        ranges = new_ranges

    return ranges


def solve(lines: list[str]) -> int:
    acc = 2026
    instructions = parse_instructions(lines)
    software = Software(acc)
    for instruction in instructions:
        software.run(instruction)
    return software.acc


def parse_instructions(lines: list[str]) -> list[Instruction]:
    instructions: list[Instruction] = []
    for line in lines:
        l = line[6:]
        if "if" in l:
            parts = l.split(" if ")
            operation_part = parts[0]
            condition_part = parts[1]

        else:
            operation_part = l
            condition_part = None

        operation_parts = operation_part.split(" ")
        if operation_parts[0] == "acc":
            operation = "+"
            operation_value = int(operation_parts[2])
        else:
            operation = "-"
            operation_value = int(operation_parts[0])

        if condition_part:
            condition_parts = condition_part.split(" ")
            condition = ">" if condition_parts[1] == ">" else "<"
            condition_value = int(condition_parts[2])
        else:
            condition = None
            condition_value = None

        instruction = Instruction(
            operation=operation,
            value=operation_value,
            condition=condition,
            condition_value=condition_value,
        )
        instructions.append(instruction)

    return instructions


def read_file(filename: str) -> list[str]:
    with open(filename, "r") as file:
        lines = file.readlines()
        return [line.strip() for line in lines if line.strip()]


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
