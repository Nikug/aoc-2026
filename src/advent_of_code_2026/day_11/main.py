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
    instructions.reverse()

    ids: list[Range] = [Range(2026, 2026)]
    for i in range(len(instructions)):
        instruction = instructions[i]
        print(f"{i}/{len(instructions)}, {len(ids)}")
        new_ids: list[Range] = []
        ids = consolidate_ranges(ids)
        for id in ids:
            if instruction.condition and instruction.condition_value is not None:
                match instruction.condition:
                    case ">":
                        # Values that are smaller than condition value stay as is
                        # Values that are larger than condition value change according to the operation
                        if id.min <= instruction.condition_value:
                            new_id_range = Range(
                                id.min, min(id.max, instruction.condition_value)
                            )
                            print("id.min smaller", new_id_range)
                            new_ids.append(new_id_range)

                        new_id_range = apply_operation(id, instruction)
                        if new_id_range.max > instruction.condition_value:
                            new_id_range = Range(
                                max(new_id_range.min, instruction.condition_value),
                                new_id_range.max,
                            )
                            print("new id.max larger", new_id_range)
                            new_ids.append(new_id_range)
                    case "<":
                        # Values that are larger than condition value stay as is
                        # Values that are smaller than condition value change according to the operation
                        if id.max >= instruction.condition_value:
                            new_id_range = Range(
                                max(id.min, instruction.condition_value), id.max
                            )
                            print("id.max larger", new_id_range)
                            new_ids.append(new_id_range)

                        new_id_range = apply_operation(id, instruction)
                        if new_id_range.min < instruction.condition_value:
                            new_id_range = Range(
                                new_id_range.min,
                                min(new_id_range.max, instruction.condition_value),
                            )
                            print("new id.min smaller", new_id_range)
                            new_ids.append(new_id_range)
            else:
                new_id = apply_operation(id, instruction)
                new_ids.append(new_id)
        ids = new_ids

    # print(sorted(ids, key=lambda x: x.min))
    total = 0
    for id in ids:
        total += id.max - id.min + 1
    return total


def consolidate_ranges(ranges: list[Range]) -> list[Range]:
    ranges.sort(key=lambda x: x.min)

    i = 0
    while i < len(ranges) - 1:
        current = ranges[i]
        next = ranges[i + 1]

        if current.max + 1 == next.min:
            current.max = next.max
            ranges.pop(i + 1)
        else:
            i += 1

    return ranges


def apply_operation(value: Range, instruction: Instruction) -> Range:
    match instruction.operation:
        case "+":
            new_min = value.min - instruction.value
            new_max = value.max - instruction.value
            return Range(new_min, new_max)
        case "-":
            new_min = instruction.value - value.min
            new_max = instruction.value - value.max
            return Range(new_min, new_max)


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
