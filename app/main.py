import sys


def main():
    sys.stdout.write("$ ")
    input = sys.stdin.readline().strip()
    sys.stdout.write(f"{input}: command not found\n")


if __name__ == "__main__":
    main()
