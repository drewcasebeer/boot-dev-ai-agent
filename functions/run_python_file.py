import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file returning the stdout, stderr, and return code if it was non-zero",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the python file to run",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The arguments to pass into the python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        working_directory_abs = os.path.abspath(working_directory)

        target_file_path = os.path.normpath(
            os.path.join(working_directory_abs, file_path)
        )

        valid_target_file = (
            os.path.commonpath([working_directory_abs, target_file_path])
            == working_directory_abs
        )

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]

        if args is not None:
            command.extend(args)

        result = subprocess.run(command, capture_output=True, text=True, timeout=30)

        returncode = (
            ""
            if result.returncode == 0
            else f"Process exited with code {result.returncode}"
        )
        stdout = "STDOUT: " + (result.stdout or "No output produced")
        stderr = "STDERR: " + (result.stderr or "No output produced")

        return "\n".join([returncode, stdout, stderr]).strip()

    except Exception as e:
        return f"Error: executing Python file: {e}"
