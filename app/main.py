import sys
import os
import subprocess
import readline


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


def parse_redirections(split_command):
    output_file = None
    stderr_file_path = None
    stdout_mode = "w"
    stderr_mode = "w"
    new_split_command = []
    i = 0
    while i < len(split_command):
        token = split_command[i]
        if token in (">", "1>"):
            if i + 1 < len(split_command):
                output_file = split_command[i + 1]
                stdout_mode = "w"
                i += 2
            else:
                i += 1
        elif token in (">>", "1>>"):
            if i + 1 < len(split_command):
                output_file = split_command[i + 1]
                stdout_mode = "a"
                i += 2
            else:
                i += 1
        elif token == "2>":
            if i + 1 < len(split_command):
                stderr_file_path = split_command[i + 1]
                stderr_mode = "w"
                i += 2
            else:
                i += 1
        elif token == "2>>":
            if i + 1 < len(split_command):
                stderr_file_path = split_command[i + 1]
                stderr_mode = "a"
                i += 2
            else:
                i += 1
        else:
            new_split_command.append(token)
            i += 1
    return new_split_command, output_file, stderr_file_path, stdout_mode, stderr_mode


def handle_exit(args):
    sys.exit(0)


def handle_echo(args):
    print(" ".join(args))


def handle_type(args):
    if not args:
        return
    target = args[0]
    if target in BUILTINS:
        print(f"{target} is a shell builtin")
    else:
        path = get_executable_path(target)
        if path:
            print(f"{target} is {path}")
        else:
            print(f"{target}: not found")


def handle_pwd(args):
    print(os.getcwd())


def handle_cd(args):
    if not args:
        return
    path = args[0]
    if path == "~":
        path = os.path.expanduser("~")
    if not os.path.exists(path):
        print(f"cd: {path}: No such file or directory")
    else:
        os.chdir(path)


BUILTINS = {
    "exit": handle_exit,
    "echo": handle_echo,
    "type": handle_type,
    "pwd": handle_pwd,
    "cd": handle_cd,
}


def complete(text, state):
    options = [cmd + " " for cmd in BUILTINS.keys() if cmd.startswith(text)]
    
    path_env = os.environ.get("PATH", "")
    paths = path_env.split(":")
    external_cmds = set()
    
    for path in paths:
        if not os.path.isdir(path):
            continue
        try:
            for filename in os.listdir(path):
                if filename.startswith(text):
                    full_path = os.path.join(path, filename)
                    if os.access(full_path, os.X_OK):
                        external_cmds.add(filename)
        except (OSError, PermissionError):
            continue
            
    options.extend([cmd + " " for cmd in sorted(external_cmds)])
    
    # Deduplicate while preserving order (options might have duplicates between builtin and external if name collides)
    # Actually set handles external dups, but builtins vs external collision? 
    # Builtins take precedence usually, but let's just dedupe purely on string
    seen = set()
    unique_options = []
    for opt in options:
        if opt not in seen:
            unique_options.append(opt)
            seen.add(opt)
            
    if state < len(unique_options):
        return unique_options[state]
    else:
        return None


def display_matches(substitution, matches, longest_match_length):
    print()
    print("  ".join([match.strip() for match in matches]))
    sys.stdout.write("$ " + readline.get_line_buffer())
    sys.stdout.flush()


def main():
    readline.set_completer(complete)
    readline.parse_and_bind("tab: complete")
    readline.parse_and_bind("set show-all-if-ambiguous off")
    readline.set_completion_display_matches_hook(display_matches)

    while True:
        sys.stdout.write("$ ")
        try:
            command = input()
        except EOFError:
            break

        split_command = parse_command(command)
        if not split_command:
            continue

        split_command, output_file, stderr_file_path, stdout_mode, stderr_mode = parse_redirections(split_command)

        stdout_file = None
        stderr_file = None
        saved_stdout = sys.stdout
        saved_stderr = sys.stderr

        try:
            if output_file:
                stdout_file = open(output_file, stdout_mode)
                sys.stdout = stdout_file
            
            if stderr_file_path:
                stderr_file = open(stderr_file_path, stderr_mode)
                sys.stderr = stderr_file

            cmd_name = split_command[0]
            args = split_command[1:]

            if cmd_name in BUILTINS:
                BUILTINS[cmd_name](args)
            else:
                executable = get_executable_path(cmd_name)
                if executable:
                   subprocess.run([cmd_name] + args, stdout=stdout_file if stdout_file else None, stderr=stderr_file if stderr_file else None)
                else:
                    print(f"{cmd_name}: command not found")
        except SystemExit:
            break
        finally:
            sys.stdout = saved_stdout
            sys.stderr = saved_stderr
            if stdout_file:
                stdout_file.close()
            if stderr_file:
                stderr_file.close()


if __name__ == "__main__":
    main()
