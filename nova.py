
#!/usr/bin/env python3

import ast
import csv
try:
    import readline
except ImportError:
    pass

variables = {}


def get_value(value):
    value = value.strip()

    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        pass

    if value in variables:
        return variables[value]

    try:
        allowed_names = {
            name: variable_value
            for name, variable_value in variables.items()
            if isinstance(variable_value, (int, float))
            and not isinstance(variable_value, bool)
        }

        return eval(value, {"__builtins__": {}}, allowed_names)

    except Exception:
        raise ValueError(f"Unknown value: {value}")



def run_code(code):
    code = code.strip()

    if code == "help":
        print(r"""
╔══════════════════════════════════════════════════════════╗
║                    NOVA COMMAND CENTER                   ║
║                  Programming Language                    ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  VARIABLES                                                ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ set      │ Create or update a variable             │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  OUTPUT                                                   ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ display  │ Display text or variable values         │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  INPUT                                                    ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ input    │ Receive user input                      │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  CONDITIONS                                               ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ if       │ Check a condition                       │   ║
║  │ elif     │ Check another condition                 │   ║
║  │ else     │ Run code when no condition matches      │   ║
║  │ end      │ End a condition block                    │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  MATHEMATICS                                              ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ +        │ Addition                                │   ║
║  │ -        │ Subtraction                             │   ║
║  │ *        │ Multiplication                          │   ║
║  │ /        │ Division                                │   ║
║  │ %        │ Modulus                                 │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  COMPARISON                                               ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ ==       │ Equal to                                │   ║
║  │ !=       │ Not equal to                            │   ║
║  │ >        │ Greater than                            │   ║
║  │ <        │ Less than                               │   ║
║  │ >=       │ Greater than or equal to                │   ║
║  │ <=       │ Less than or equal to                   │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  UTILITIES                                                ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ clear    │ Clear the terminal                      │   ║
║  │ help     │ Show this command center                │   ║
║  │ exit     │ Exit NOVA                               │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
╠══════════════════════════════════════════════════════════╣
║  Type a command at the ⟢ prompt to get started.          ║
╚══════════════════════════════════════════════════════════╝
""")
        return

    if code == "clear":
        import os
        os.system("cls" if os.name == "nt" else "clear")
        return

    if code.startswith("set "):
        statement = code[4:]

        if "=" not in statement:
            print("NOVA Error: Missing =")
            return

        name, value = statement.split("=", 1)
        name = name.strip()

        if not name.isidentifier():
            print("NOVA Error: Invalid variable name")
            return

        try:
            variables[name] = get_value(value)
        except ValueError as error:
            print(f"NOVA Error: {error}")

    elif code.startswith("display "):
        try:
            values = next(csv.reader([code[8:]], skipinitialspace=True, quoting=csv.QUOTE_NONE))
            result = []

            for v in values:
                v = v.strip()
                result.append(str(get_value(v)))

            print(" ".join(result))

        except ValueError as error:
            print(f"NOVA Error: {error}")

    elif code.startswith("input "):
        name = code[6:].strip()

        if not name.isidentifier():
            print("NOVA Error: Invalid variable name")
            return

        variables[name] = input()

    else:
        print("NOVA Error: Unknown command")



def execute_block(lines):
    i = 0

    while i < len(lines):
        code = lines[i].strip()

        if not code:
            i += 1
            continue

        if code.startswith("if "):
            branches = [(code[3:].strip(), [])]
            else_lines = None
            current = branches[0][1]
            depth = 1
            i += 1

            while i < len(lines):
                line = lines[i].strip()

                if line.startswith("if "):
                    depth += 1

                elif line == "end":
                    depth -= 1
                    if depth == 0:
                        break

                elif depth == 1 and line.startswith("elif "):
                    branches.append((line[5:].strip(), []))
                    current = branches[-1][1]
                    i += 1
                    continue

                elif depth == 1 and line == "else":
                    else_lines = []
                    current = else_lines
                    i += 1
                    continue

                current.append(lines[i])
                i += 1

            if depth != 0:
                print("NOVA Error: Missing end")
                return

            try:
                executed = False

                for condition, branch_lines in branches:
                    result = eval(
                        condition,
                        {"__builtins__": {}},
                        variables
                    )

                    if result:
                        execute_block(branch_lines)
                        executed = True
                        break

                if not executed and else_lines is not None:
                    execute_block(else_lines)

            except Exception:
                print("NOVA Error: Invalid condition")

        elif code in ("else", "elif") or code.startswith("elif "):
            print(f"NOVA Error: Unexpected {code}")
            return

        elif code == "end":
            print("NOVA Error: Unexpected end")
            return

        else:
            run_code(code)

        i += 1



def main():
    import sys
    from pathlib import Path

    if len(sys.argv) > 1:
        file_path = Path(sys.argv[1])

        if not file_path.is_file():
            print(f"NOVA Error: File not found: {file_path}")
            return

        print(f"Running {file_path.name}...")

        try:
            execute_block(file_path.read_text().splitlines())
        except OSError as error:
            print(f"NOVA Error: {error}")

        return


    print()
    print(":::::::::::NOVA Programming Language:::::::::::")
    print("Type 'exit' to quit\n")

    pending_block = []
    depth = 0

    while True:
        try:
            prompt = "... " if depth > 0 else "⟢ "
            code = input(prompt)
            stripped = code.strip()

            if stripped == "exit" and depth == 0:
                print("Goodbye!")
                break

            if depth > 0:
                pending_block.append(code)

                if stripped.startswith("if "):
                    depth += 1
                elif stripped == "end":
                    depth -= 1

                if depth == 0:
                    execute_block(pending_block)
                    pending_block = []

            elif stripped.startswith("if "):
                pending_block = [code]
                depth = 1

            elif stripped:
                run_code(code)

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break



if __name__ == "__main__":
    main()
