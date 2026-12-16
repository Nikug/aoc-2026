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
    result = solve(lines)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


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
