import sys


def main(args: list[str]) -> None:
    filename = args[0]
    print(f"Input file: {filename}")
    print("Hello from advent-of-code-2026!")


if __name__ == "__main__":
    main(sys.argv[1:])
