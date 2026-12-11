import pathlib
import sys
import time
from dataclasses import dataclass


@dataclass
class Settings:
    seed: str
    start: int
    length: int


def main(filename: str) -> None:
    settings = read_file(filename)

    start = time.perf_counter()
    # result = solve(settings)
    result = solve2(settings)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


def solve2(settings: Settings) -> str:
    # First we calculate how many iterations is required to get password
    # of sufficient length (j)
    # Then, we know that the password will recide in the final chunk
    # The final chunk is a string starting from j-1 to 2 * j-1 + 1 (end exclusive)
    # So we calculate a string that contains the final chunk, take the final chunk
    # and reverse it and find the password in it

    settings.start += 100000000000000

    password_length = len(settings.seed)
    j = 1
    while password_length < settings.start + settings.length:
        password_length += j
        j += 1

    # We need j*2 to have 1 more iteration
    i = 0
    text = settings.seed
    while len(text) < j * 2:
        slice = text[i : 2 * i + 1]
        text += slice[::-1]
        i += 1

    # Take the password from the non-reversed chunk and reverse only the password
    last_chunk = text[j - 1 : 2 * j - 1 + 1]
    start = password_length - settings.start - settings.length
    end = start + settings.length
    password = last_chunk[start:end]
    password = password[::-1]

    return password


def solve(settings: Settings) -> str:
    i = 0
    text = settings.seed
    while len(text) < settings.start + settings.length:
        slice = text[i : 2 * i + 1]
        text += slice[::-1]
        i += 1
    return text[settings.start - 1 : settings.start + settings.length - 1]


def read_file(filename: str) -> Settings:
    with open(filename, "r") as file:
        lines = file.readlines()
        seed_line = lines[0]
        start_line = lines[1]
        length_line = lines[2]

        return Settings(
            seed=seed_line.split(":")[1].strip(),
            start=int(start_line.split(":")[1].strip()),
            length=int(length_line.split(":")[1].strip()),
        )


if __name__ == "__main__":
    filename = sys.argv[1]
    path = pathlib.Path(__file__).parent.resolve()
    filepath = path.joinpath(filename)
    main(str(filepath))
