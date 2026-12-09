
#!/usr/bin/env python3

import ast
import csv
import sys

try:
    import readline
except ImportError:
    pass

try:
    from _nova_build_version import VERSION
except ImportError:
    VERSION = "0.1.13"

variables = {}

def get_value(value):
    value = value.strip()

    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        pass

    try:
        allowed_names = {
            name: variable_value
            for name, variable_value in variables.items()
            if isinstance(variable_value, (int, float, list, tuple, str))
            and not isinstance(variable_value, bool)
        }

        return eval(value, {"__builtins__": {}}, allowed_names)

    except Exception:
        raise ValueError(f"Unknown value: {value}")

def report_error(message, line_number=None):
    if line_number is None:
        print(f"NOVA Error: {message}")
    else:
        print(f"NOVA Error (Line {line_number}): {message}")

def run_code(code, line_number=None):
    code = code.strip()

    if not code or code.startswith("#"):
        return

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
║  │ end      │ End a condition block                   │   ║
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
║  COMMENTS                                                 ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ #        │ Write a comment                         │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  LISTS                                                    ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ []       │ Create a list                           │   ║
║  │ [index]  │ Access a list item                      │   ║
║  │ append   │ Add an item to a list                   │   ║
║  │ remove   │ Remove an item from a list              │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  LOOPS                                                    ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ repeat   │ Repeat code a number of times           │   ║
║  │ while    │ Repeat while a condition is true        │   ║
║  │ for      │ Iterate over each item in a collection  │   ║
║  │ end      │ End a loop                              │   ║
║  └──────────┴─────────────────────────────────────────┘   ║
║                                                          ║
║  FUNCTIONS                                                ║
║  ┌──────────┬─────────────────────────────────────────┐   ║
║  │ function │ Define a function                       │   ║
║  │ call     │ Call a function                         │   ║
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
            report_error("Missing =", line_number)
            return

        name, value = statement.split("=", 1)
        name = name.strip()

        try:
            target = ast.parse(name, mode="eval").body
            new_value = get_value(value)

            if isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name):
                list_name = target.value.id
                index = ast.literal_eval(target.slice)

                if list_name not in variables:
                    raise ValueError(f"Unknown variable: {list_name}")

                if not isinstance(variables[list_name], list):
                    raise ValueError(f"{list_name} is not a list")

                if not isinstance(index, int):
                    raise ValueError("List index must be an integer")

                variables[list_name][index] = new_value

            elif isinstance(target, ast.Name):
                variables[name] = new_value

            else:
                raise ValueError("Invalid assignment target")

        except (ValueError, SyntaxError, IndexError, TypeError) as error:
            report_error(error, line_number)


    elif code.startswith("append "):
        try:
            parts = code[7:].split(",", 1)

            if len(parts) != 2:
                raise ValueError("Usage: append list, value")

            name = parts[0].strip()

            if name not in variables:
                raise ValueError(f"Unknown variable: {name}")

            if not isinstance(variables[name], list):
                raise ValueError(f"{name} is not a list")

            variables[name].append(get_value(parts[1]))

        except ValueError as error:
            report_error(error, line_number)


    elif code.startswith("remove "):
        try:
            parts = code[7:].split(",", 1)

            if len(parts) != 2:
                raise ValueError("Usage: remove list, value")

            name = parts[0].strip()

            if name not in variables:
                raise ValueError(f"Unknown variable: {name}")

            if not isinstance(variables[name], list):
                raise ValueError(f"{name} is not a list")

            item = get_value(parts[1])
            variables[name].remove(item)

        except ValueError as error:
            report_error(error, line_number)



    elif code.startswith("display "):
        try:
            parsed = ast.parse(f"({code[8:]},)", mode="eval").body
            values = [ast.unparse(value) for value in parsed.elts]
            result = []

            for v in values:
                result.append(str(get_value(v)))

            print(" ".join(result))

        except ValueError as error:
            report_error(error, line_number)

    elif code.startswith("input "):
        name = code[6:].strip()

        if not name.isidentifier():
            report_error("Invalid variable name", line_number)
            return

        variables[name] = input()

    else:
        report_error("Unknown command", line_number)


def execute_block(lines, start_line=1, show_line_numbers=True):
    numbered_lines = []

    for offset, item in enumerate(lines):
        if isinstance(item, tuple):
            numbered_lines.append(item)
        else:
            numbered_lines.append((item, start_line + offset))

    i = 0

    while i < len(numbered_lines):
        raw_code, line_number = numbered_lines[i]
        code = raw_code.strip()

        if not code or code.startswith("#"):
            i += 1
            continue

        # IF / ELIF / ELSE
        if code.startswith("if "):
            branches = [(code[3:].strip(), [], line_number if show_line_numbers else None)]
            else_lines = None
            current = branches[0][1]
            depth = 1
            i += 1

            while i < len(numbered_lines):
                line, current_line = numbered_lines[i]
                line = line.strip()

                if line.startswith(("if ", "repeat ", "while ", "for ")):
                    depth += 1

                elif line == "end":
                    depth -= 1
                    if depth == 0:
                        break

                elif depth == 1 and line.startswith("elif "):
                    branches.append((line[5:].strip(), [], current_line))
                    current = branches[-1][1]
                    i += 1
                    continue

                elif depth == 1 and line == "else":
                    else_lines = []
                    current = else_lines
                    i += 1
                    continue

                current.append(numbered_lines[i])
                i += 1

            if depth != 0:
                report_error("Missing end", line_number if show_line_numbers else None)
                return

            try:
                executed = False

                for condition, branch_lines, branch_line in branches:
                    result = eval(condition, {"__builtins__": {}}, variables)

                    if result:
                        execute_block(branch_lines, show_line_numbers=show_line_numbers)
                        executed = True
                        break

                if not executed and else_lines is not None:
                    execute_block(else_lines, show_line_numbers=show_line_numbers)

            except Exception:
                report_error("Invalid condition", line_number if show_line_numbers else None)

        # REPEAT LOOP
        elif code.startswith("repeat "):
            try:
                count = get_value(code[7:].strip())

                if not isinstance(count, int) or isinstance(count, bool):
                    raise ValueError("Repeat count must be an integer")

                if count < 0 or count > 10000:
                    raise ValueError("Repeat count must be between 0 and 10000")

                body = []
                depth = 1
                i += 1

                while i < len(numbered_lines):
                    line, current_line = numbered_lines[i]
                    line = line.strip()

                    if line.startswith(("if ", "repeat ", "while ", "for ")):
                        depth += 1

                    elif line == "end":
                        depth -= 1
                        if depth == 0:
                            break

                    body.append(numbered_lines[i])
                    i += 1

                if depth != 0:
                    report_error("Missing end", line_number if show_line_numbers else None)
                    return

                for _ in range(count):
                    execute_block(body, show_line_numbers=show_line_numbers)

            except ValueError as error:
                report_error(error, line_number if show_line_numbers else None)

        # FOR LOOP
        elif code.startswith("for "):
            statement = code[4:].strip()
            body = []
            depth = 1
            i += 1

            while i < len(numbered_lines):
                line, current_line = numbered_lines[i]
                line = line.strip()

                if line.startswith(("if ", "repeat ", "while ", "for ")):
                    depth += 1

                elif line == "end":
                    depth -= 1
                    if depth == 0:
                        break

                body.append(numbered_lines[i])
                i += 1

            if depth != 0:
                report_error("Missing end", line_number if show_line_numbers else None)
                return

            try:
                variable, separator, expression = statement.partition(" in ")

                if not separator or not variable.isidentifier() or not expression.strip():
                    raise ValueError("Usage: for variable in iterable")

                iterable = get_value(expression.strip())

                if not isinstance(iterable, (list, tuple, str)):
                    raise ValueError("For loop requires a list, tuple, or string")

                items = list(iterable)

                if len(items) > 10000:
                    raise ValueError("For loop limit is 10000 items")

                for item in items:
                    variables[variable] = item
                    execute_block(body, show_line_numbers=show_line_numbers)

            except ValueError as error:
                report_error(error, line_number if show_line_numbers else None)

        # WHILE LOOP
        elif code.startswith("while "):
            condition = code[6:].strip()
            body = []
            depth = 1
            i += 1

            while i < len(numbered_lines):
                line, current_line = numbered_lines[i]
                line = line.strip()

                if line.startswith(("if ", "repeat ", "while ", "for ")):
                    depth += 1

                elif line == "end":
                    depth -= 1
                    if depth == 0:
                        break

                body.append(numbered_lines[i])
                i += 1

            if depth != 0:
                report_error("Missing end", line_number if show_line_numbers else None)
                return

            try:
                iterations = 0

                while eval(condition, {"__builtins__": {}}, variables):
                    execute_block(body, show_line_numbers=show_line_numbers)
                    iterations += 1

                    if iterations >= 10000:
                        report_error("While loop limit reached", line_number if show_line_numbers else None)
                        break

            except Exception:
                report_error("Invalid while condition", line_number if show_line_numbers else None)

        elif code.startswith("elif ") or code == "else":
            report_error(f"Unexpected {code}", line_number if show_line_numbers else None)
            return

        elif code == "end":
            report_error("Unexpected end", line_number if show_line_numbers else None)
            return

        else:
            run_code(code, line_number if show_line_numbers else None)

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
            report_error(error, line_number)

        return


    print()
    print(":::::::::::NOVA Programming Language:::::::::::")
    print("◆ Type 'help' for commands")
    print("⏻ Type 'exit' to quit\n")

    pending_block = []
    depth = 0
    line_number = 0

    while True:
        try:
            prompt = "... " if depth > 0 else "⟢ "
            code = input(prompt)
            line_number += 1
            stripped = code.strip()

            if stripped == "exit" and depth == 0:
                print("Goodbye!")
                break

            if depth > 0:
                pending_block.append((code, line_number))

                if stripped.startswith(("if ", "repeat ", "while ", "for ")):
                    depth += 1

                elif stripped == "end":
                    depth -= 1

                if depth == 0:
                    execute_block(pending_block, show_line_numbers=False)
                    pending_block = []

            elif stripped.startswith(("if ", "repeat ", "while ", "for ")):
                pending_block = [(code, line_number)]
                depth = 1

            elif stripped:
                run_code(code)

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

if __name__ == "__main__":
    if "--version" in sys.argv:
        print(f"NOVA {VERSION}")
        sys.exit(0)

    elif "--update" in sys.argv:
        from updater import update_nova
        update_nova(VERSION)
        sys.exit(0)

    main()

