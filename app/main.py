import sys


def main():
    while True:
        sys.stdout.write("$ ")
        command = input()
        split_command = command.split(" ")
        if split_command[0] == "exit":
            break
        elif split_command[0] == "echo":
            print(" ".join(split_command[1:]))
        else:
            print(f"{split_command[0]}: command not found")


if __name__ == "__main__":
    main()
