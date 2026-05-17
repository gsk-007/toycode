import os
import subprocess

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        # Will be True or False
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]

        if args is not None:
            command.extend(args)

        cp = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)

        output = ""

        if cp.returncode != 0:
            output += f"Process exited with code {cp.returncode}\n"

        if (not cp.stdout) and (not cp.stderr):
           output += "No output produced"

        if cp.stdout:
            output += f"STDOUT: {cp.stdout}\n"

        if cp.stderr:
            output += f"STDERR: {cp.stderr}"

        return output

    except Exception as e:
        return f"Error: executing Python file:{e}"