import sys
import os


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
            cmd = split_command[1]
            if cmd in ["echo", "exit", "type"]:
                print(f"{cmd} is a shell builtin")
            else:
                path_env = os.environ.get("PATH", "")
                paths = path_env.split(":")
                found = False
                for path in paths:
                    full_path = os.path.join(path, cmd)
                    if os.path.exists(full_path) and os.access(full_path, os.X_OK):
                        print(f"{cmd} is {full_path}")
                        found = True
                        break
                if not found:
                    print(f"{cmd}: not found")
        else:
            print(f"{split_command[0]}: command not found")


if __name__ == "__main__":
    main()
