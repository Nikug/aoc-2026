import pathlib
import sys
import time
from dataclasses import dataclass
from enum import Enum
from typing import cast


@dataclass
class Vector2:
    x: int
    y: int

    def __add__(self, other: Vector2):
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2):
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self, other: int):
        return Vector2(self.x * other, self.y * other)


class InstructionType(Enum):
    AT = (1,)
    FROM = (2,)
    BETWEEN = (3,)


@dataclass
class Instruction:
    id: str
    type: InstructionType
    offset: Vector2 | None
    offset_from: str | None
    between: list[str] | None


@dataclass
class Dependency:
    id: str
    dependencies: list[str]
    instruction: Instruction


@dataclass
class Split:
    id: str
    nodes: list[str]
    offset: Vector2
    instruction: Instruction


def main(filename: str) -> None:
    lines = read_file(filename)

    start = time.perf_counter()
    # result = solve(lines)
    result = solve4(lines)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve4(lines: list[str]) -> str:
    instructions = parse_instructions(lines)

    offsets: dict[str, dict[str, Vector2]] = {}

    for instruction in instructions:
        if (
            instruction.type == InstructionType.FROM
            and instruction.offset
            and instruction.offset_from
        ):
            source = offsets.get(instruction.id, {})
            target = offsets.get(instruction.offset_from, {})

            source[instruction.offset_from] = instruction.offset * -1
            target[instruction.id] = instruction.offset

            offsets[instruction.id] = source
            offsets[instruction.offset_from] = target

    for instruction in instructions:
        if instruction.type == InstructionType.BETWEEN and instruction.between:
            if instruction.id in offsets and instruction.id == "HDRPNG":
                print(instruction.id, offsets[instruction.id])
                print(instruction.between[0], offsets[instruction.between[0]])
                print(instruction.between[1], offsets[instruction.between[1]])

    return ""


def solve3(lines: list[str]) -> str:
    instructions = parse_instructions(lines)

    # After looking at the input for a while, when travelling from X
    # all the values seem to cancel out at some point
    # Find and follow the path of cancelling values until we find known points

    visited: set[str] = set()
    splits = find_splits_from_node(instructions, "X", Vector2(0, 0), visited)
    print("starting from", len(splits))
    while splits:
        split = splits.pop(0)
        center = find_splits_from_node(instructions, split.id, split.offset, visited)

        for i in range(len(center)):
            for j in range(1, len(center)):
                if center[i].id == center[j].id and center[i].offset - center[
                    j
                ].offset == Vector2(0, 0):
                    splits.append(
                        Split(
                            id=center[i].id,
                            nodes=center[i].nodes,
                            offset=Vector2(0, 0),
                            instruction=center[i].instruction,
                        )
                    )

    return ""


def find_splits_from_node(
    instructions: list[Instruction], node: str, offset: Vector2, visited: set[str]
) -> list[Split]:
    result: list[Split] = []
    if node in visited:
        return result
    for instruction in instructions:
        match instruction.type:
            case InstructionType.AT:
                if instruction.id == node:
                    print(f"Found end at {node} {offset}")
            case InstructionType.FROM:
                if instruction.id == node:
                    visited.add(node)
                    next_node = cast(str, instruction.offset_from)
                    new_offset = cast(Vector2, instruction.offset) + offset
                    result += find_splits_from_node(
                        instructions, next_node, new_offset, visited
                    )
                elif instruction.offset_from == node:
                    visited.add(node)
                    next_node = instruction.id
                    new_offset = cast(Vector2, instruction.offset) - offset
                    result += find_splits_from_node(
                        instructions, next_node, new_offset, visited
                    )
            case InstructionType.BETWEEN:
                if not instruction.between:
                    continue

                if instruction.id == node:
                    visited.add(node)
                    left_node = instruction.between[0]
                    right_node = instruction.between[1]
                    result += find_splits_from_node(
                        instructions, left_node, offset, visited
                    )
                    result += find_splits_from_node(
                        instructions, right_node, offset, visited
                    )
                if instruction.between[0] == node or instruction.between[1] == node:
                    visited.add(node)
                    result.append(
                        Split(
                            id=instruction.id,
                            offset=offset,
                            nodes=instruction.between,
                            instruction=instruction,
                        )
                    )

    return result


def solve2(lines: list[str]) -> str:
    instructions = parse_instructions(lines)

    # Place known positions using expanded part 1 logic
    positions: dict[str, Vector2] = {}
    for instruction in instructions:
        if instruction.type == InstructionType.AT and instruction.offset:
            positions[instruction.id] = instruction.offset

    remaining_instructions = [
        instruction
        for instruction in instructions
        if instruction.type != InstructionType.AT
    ]
    while remaining_instructions:
        for i in range(len(remaining_instructions)):
            instruction = remaining_instructions[i]
            match instruction.type:
                case InstructionType.FROM:
                    if (
                        instruction.offset_from
                        and instruction.offset
                        and instruction.offset_from in positions
                    ):
                        positions[instruction.id] = (
                            positions[instruction.offset_from] + instruction.offset
                        )
                        remaining_instructions.pop(i)
                        break

                    if (
                        instruction.offset_from
                        and instruction.offset
                        and instruction.id in positions
                    ):
                        positions[instruction.offset_from] = (
                            positions[instruction.id] - instruction.offset
                        )
                        remaining_instructions.pop(i)
                        break
                case InstructionType.BETWEEN:
                    if (
                        instruction.between
                        and instruction.between[0] in positions
                        and instruction.between[1] in positions
                    ):
                        first = positions[instruction.between[0]]
                        second = positions[instruction.between[1]]
                        new_position = Vector2(
                            (first.x + second.x) // 2, (first.y + second.y) // 2
                        )
                        positions[instruction.id] = new_position
                        remaining_instructions.pop(i)
                        break

                    if (
                        instruction.between
                        and instruction.id in positions
                        and instruction.between[0] in positions
                    ):
                        first = positions[instruction.id]
                        second = positions[instruction.between[0]]
                        diff = first - second
                        new_position = first + diff
                        positions[instruction.between[1]] = new_position
                        remaining_instructions.pop(i)
                        break

                    if (
                        instruction.between
                        and instruction.id in positions
                        and instruction.between[1] in positions
                    ):
                        first = positions[instruction.id]
                        second = positions[instruction.between[1]]
                        diff = first - second
                        new_position = first + diff
                        positions[instruction.between[0]] = new_position
                        remaining_instructions.pop(i)
                        break
        else:
            # If there are no new changes, stop looping
            break

    # Build instruction dependency graph for X
    search: list[str] = ["X"]
    dependency_graph: dict[str, list[str]] = {}
    all_instructions = [*instructions]
    while search:
        for i in range(len(all_instructions)):
            instruction = all_instructions[i]

            if instruction.id in search:
                index = search.index(instruction.id)
                search.pop(index)

                if instruction.type == InstructionType.AT:
                    # No need to do anything
                    pass
                elif (
                    instruction.type == InstructionType.FROM and instruction.offset_from
                ):
                    dependencies = dependency_graph.get(instruction.id, [])
                    dependencies.append(instruction.offset_from)
                    dependency_graph[instruction.id] = dependencies

                    dependencies = dependency_graph.get(instruction.offset_from, [])
                    dependencies.append(instruction.id)
                    dependency_graph[instruction.offset_from] = dependencies

                    if instruction.offset_from not in search:
                        search.append(instruction.offset_from)
                elif (
                    instruction.type == InstructionType.BETWEEN and instruction.between
                ):
                    dependencies = dependency_graph.get(instruction.id, [])
                    dependencies.append(instruction.between[0])
                    dependencies.append(instruction.between[1])
                    dependency_graph[instruction.id] = dependencies

                    dependencies = dependency_graph.get(instruction.between[0], [])
                    dependencies.append(instruction.id)
                    dependencies.append(instruction.between[1])
                    dependency_graph[instruction.between[0]] = dependencies

                    dependencies = dependency_graph.get(instruction.between[1], [])
                    dependencies.append(instruction.id)
                    dependencies.append(instruction.between[0])
                    dependency_graph[instruction.between[1]] = dependencies

                    if instruction.between[0] not in search:
                        search.append(instruction.between[0])
                    if instruction.between[1] not in search:
                        search.append(instruction.between[1])

                all_instructions.pop(i)
                break

            if instruction.offset_from and instruction.offset_from in search:
                index = search.index(instruction.offset_from)
                search.pop(index)

                dependencies = dependency_graph.get(instruction.offset_from, [])
                dependencies.append(instruction.id)
                dependency_graph[instruction.offset_from] = dependencies

                dependencies = dependency_graph.get(instruction.id, [])
                dependencies.append(instruction.offset_from)
                dependency_graph[instruction.id] = dependencies

                if instruction.id not in search:
                    search.append(instruction.id)
                all_instructions.pop(i)
                break

            if instruction.between and instruction.between[0] in search:
                index = search.index(instruction.between[0])
                search.pop(index)

                dependencies = dependency_graph.get(instruction.between[0], [])
                dependencies.append(instruction.id)
                dependencies.append(instruction.between[1])
                dependency_graph[instruction.between[0]] = dependencies

                dependencies = dependency_graph.get(instruction.between[1], [])
                dependencies.append(instruction.id)
                dependencies.append(instruction.between[0])
                dependency_graph[instruction.between[1]] = dependencies

                dependencies = dependency_graph.get(instruction.id, [])
                dependencies.append(instruction.between[0])
                dependencies.append(instruction.between[1])
                dependency_graph[instruction.id] = dependencies

                if instruction.id not in search:
                    search.append(instruction.id)
                if instruction.between[1] not in search:
                    search.append(instruction.between[1])

                all_instructions.pop(i)
                break

            if instruction.between and instruction.between[1] in search:
                index = search.index(instruction.between[1])
                search.pop(index)

                dependencies = dependency_graph.get(instruction.between[0], [])
                dependencies.append(instruction.id)
                dependencies.append(instruction.between[1])
                dependency_graph[instruction.between[0]] = dependencies

                dependencies = dependency_graph.get(instruction.between[1], [])
                dependencies.append(instruction.id)
                dependencies.append(instruction.between[0])
                dependency_graph[instruction.between[1]] = dependencies

                dependencies = dependency_graph.get(instruction.id, [])
                dependencies.append(instruction.between[0])
                dependencies.append(instruction.between[1])
                dependency_graph[instruction.id] = dependencies

                if instruction.id not in search:
                    search.append(instruction.id)
                if instruction.between[0] not in search:
                    search.append(instruction.between[0])

                all_instructions.pop(i)
                break

        else:
            break

    for key, value in dependency_graph.items():
        print(f"{key} -> {','.join(value)}")

    print(f"{'#' * 20} All unknown deps {'#' * 20}")
    for key, value in dependency_graph.items():
        not_known = [id for id in value if id not in positions]
        if not_known:
            print(f"{key} -> {','.join(not_known)}")
    print(len(dependency_graph), len(instructions))
    return ""


def solve(lines: list[str]) -> str:
    instructions = parse_instructions(lines)
    positions: dict[str, Vector2] = {}
    for instruction in instructions:
        if instruction.type == InstructionType.AT and instruction.offset:
            positions[instruction.id] = instruction.offset

    remaining_instructions = [
        instruction
        for instruction in instructions
        if instruction.type != InstructionType.AT
    ]
    while remaining_instructions:
        for i in range(len(remaining_instructions)):
            instruction = remaining_instructions[i]
            match instruction.type:
                case InstructionType.FROM:
                    if (
                        instruction.offset_from
                        and instruction.offset
                        and instruction.offset_from in positions
                    ):
                        positions[instruction.id] = (
                            positions[instruction.offset_from] + instruction.offset
                        )
                        remaining_instructions.pop(i)
                        break
                case InstructionType.BETWEEN:
                    if (
                        instruction.between
                        and instruction.between[0] in positions
                        and instruction.between[1] in positions
                    ):
                        first = positions[instruction.between[0]]
                        second = positions[instruction.between[1]]
                        new_position = Vector2(
                            (first.x + second.x) // 2, (first.y + second.y) // 2
                        )
                        positions[instruction.id] = new_position
                        remaining_instructions.pop(i)
                        break
        else:
            # If there are no new changes, stop looping
            break

    shovel_position = positions["SHOVEL"]

    return f"{shovel_position.x},{shovel_position.y}"


def parse_instructions(lines: list[str]) -> list[Instruction]:
    instructions: list[Instruction] = []
    for line in lines:
        match line:
            case _ if "at" in line:
                parts = line.split(" ")
                offsets = parts[3].split(",")
                instructions.append(
                    Instruction(
                        id=parts[0],
                        type=InstructionType.AT,
                        offset=Vector2(int(offsets[0]), int(offsets[1])),
                        offset_from=None,
                        between=None,
                    )
                )
            case _ if "from" in line:
                parts = line.split(" ")
                offsets = parts[2].split(",")
                instructions.append(
                    Instruction(
                        id=parts[0],
                        type=InstructionType.FROM,
                        offset=Vector2(int(offsets[0]), int(offsets[1])),
                        offset_from=parts[4],
                        between=None,
                    )
                )
            case _ if "between" in line:
                parts = line.split(" ")
                instructions.append(
                    Instruction(
                        id=parts[0],
                        type=InstructionType.BETWEEN,
                        offset=None,
                        offset_from=None,
                        between=[parts[3], parts[5]],
                    )
                )
            case _:
                raise Exception(f"Unknown line: {line}")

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
