import sys
import os
import subprocess


def get_executable_path(cmd):
    path_env = os.environ.get("PATH", "")
    paths = path_env.split(":")
    for path in paths:
        full_path = os.path.join(path, cmd)
        if os.path.exists(full_path) and os.access(full_path, os.X_OK):
            return full_path
    return None


def parse_command(command):
    args = []
    current_arg = []
    in_single_quotes = False
    in_double_quotes = False
    i = 0
    
    while i < len(command):
        char = command[i]
        
        if char == "'" and not in_double_quotes:
            in_single_quotes = not in_single_quotes
            i += 1
        elif char == '"' and not in_single_quotes:
            if not in_double_quotes:
                in_double_quotes = True
            else:
                in_double_quotes = False
            i += 1
        elif char == " " and not in_single_quotes and not in_double_quotes:
            if current_arg:
                args.append("".join(current_arg))
                current_arg = []
            i += 1
        elif char == "\\" and not in_single_quotes:
            if in_double_quotes:
                # Inside double quotes, only escape \ and "
                if i + 1 < len(command) and command[i+1] in ['\\', '"', '\n']:
                    current_arg.append(command[i+1])
                    i += 2
                else:
                    current_arg.append(char)
                    i += 1
            else:
                # Outside quotes, escape everything
                if i + 1 < len(command):
                    current_arg.append(command[i+1])
                    i += 2
                else:
                    current_arg.append(char)
                    i += 1
        else:
            current_arg.append(char)
            i += 1
            
    if current_arg:
        args.append("".join(current_arg))
        
    return args


def main():
    while True:
        sys.stdout.write("$ ")
        try:
            command = input()
        except EOFError:
            break

        split_command = parse_command(command)
        if not split_command:
            continue

        # Handle output redirection
        output_file = None
        if ">" in split_command:
            idx = split_command.index(">")
            if idx + 1 < len(split_command):
                output_file = split_command[idx + 1]
                split_command = split_command[:idx]
        elif "1>" in split_command:
            idx = split_command.index("1>")
            if idx + 1 < len(split_command):
                output_file = split_command[idx + 1]
                split_command = split_command[:idx]

        stdout_file = None
        saved_stdout = sys.stdout

        try:
            if output_file:
                stdout_file = open(output_file, "w")
                # Redirect sys.stdout for builtins
                sys.stdout = stdout_file

            cmd_name = split_command[0]
            if cmd_name == "exit":
                break
            elif cmd_name == "echo":
                print(" ".join(split_command[1:]))
            elif cmd_name == "type":
                target = split_command[1]
                if target in ["echo", "exit", "type", "pwd"]:
                    print(f"{target} is a shell builtin")
                else:
                    path = get_executable_path(target)
                    if path:
                        print(f"{target} is {path}")
                    else:
                        print(f"{target}: not found")
            elif cmd_name == "pwd":
                print(os.getcwd())
            elif cmd_name == "cd":
                path = split_command[1]
                if path == "~":
                    path = os.path.expanduser("~")
                if not os.path.exists(path):
                    print(f"cd: {path}: No such file or directory")
                else:
                    os.chdir(path)
            else:
                executable = get_executable_path(cmd_name)
                if executable:
                   subprocess.run(split_command, stdout=stdout_file if stdout_file else None)
                else:
                    print(f"{cmd_name}: command not found")
        finally:
            # Restore stdout
            sys.stdout = saved_stdout
            if stdout_file:
                stdout_file.close()


if __name__ == "__main__":
    main()
