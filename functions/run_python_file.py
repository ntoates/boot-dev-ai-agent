import os
import subprocess
import sys


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Run a Python script and return its output and errors.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the Python script to run, relative to the working directory."
                },
                "args": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "Optional command-line arguments in order, one string per argument."
                }
            },
            "required": ["file_path"]
        }
    }
}


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        root = os.path.abspath(working_directory)
        path = os.path.join(root, file_path)
        outside_error = (
            f'Error: Cannot execute "{file_path}" as it is outside '
            "the permitted working directory"
        )
        if os.path.commonpath([root, os.path.abspath(path)]) != root:
            return outside_error

        real_root = os.path.realpath(root)
        real_path = os.path.realpath(path)
        if os.path.commonpath([real_root, real_path]) != real_root:
            return outside_error

        if not os.path.isfile(real_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = [sys.executable, real_path]
        if args:
            command.extend(args)

        result = subprocess.run(
            command, cwd=real_root, capture_output=True, text=True, timeout=30
        )

        output = []
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        if not result.stdout and not result.stderr:
            output.append("No output produced")
        if result.stdout:
            output.append(f"STDOUT: {result.stdout}")
        if result.stderr:
            output.append(f"STDERR: {result.stderr}")
        return "\n".join(output)
    except Exception as e:
        return f"Error: executing Python file: {e}"
