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
    result = solve(settings)
    duration = time.perf_counter() - start

    print(f"result: {result}")
    print(f"duration: {duration}")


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
