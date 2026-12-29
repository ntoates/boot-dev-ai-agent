import os

from config import MAX_CHARS


schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Read a text file and mark the result if it was truncated.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the text file to read, relative to the working directory."
                }
            },
            "required": ["file_path"]
        }
    }
}


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        root = os.path.abspath(working_directory)
        path = os.path.join(root, file_path)
        outside_error = (
            f'Error: Cannot read "{file_path}" as it is outside '
            "the permitted working directory"
        )
        if os.path.commonpath([root, os.path.abspath(path)]) != root:
            return outside_error

        real_root = os.path.realpath(root)
        real_path = os.path.realpath(path)
        if os.path.commonpath([real_root, real_path]) != real_root:
            return outside_error

        if not os.path.isfile(real_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(real_path, encoding="utf-8") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as error:
        return f"Error: {error}"
