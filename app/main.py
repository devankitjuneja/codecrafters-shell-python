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
        elif split_command[0] == "type":
            if split_command[1] == "echo":
                print("echo is a shell builtin")
            elif split_command[1] == "exit":
                print("exit is a shell builtin")
            elif split_command[1] == "type":
                print("type is a shell builtin")
            else:
                print(f"{split_command[1]}: not found")
        else:
            print(f"{split_command[0]}: command not found")


if __name__ == "__main__":
    main()
