import os


schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Create or overwrite a text file, creating missing parent directories.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to write, relative to the working directory."
                },
                "content": {
                    "type": "string",
                    "description": "Complete text to write, replacing any existing contents."
                }
            },
            "required": ["file_path", "content"]
        }
    }
}


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        root = os.path.abspath(working_directory)
        path = os.path.join(root, file_path)
        outside_error = (
            f'Error: Cannot write to "{file_path}" as it is outside '
            "the permitted working directory"
        )
        if os.path.commonpath([root, os.path.abspath(path)]) != root:
            return outside_error

        real_root = os.path.realpath(root)
        real_path = os.path.realpath(path)
        if os.path.commonpath([real_root, real_path]) != real_root:
            return outside_error

        if os.path.isdir(real_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(real_path), exist_ok=True)
        with open(real_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as error:
        return f"Error: {error}"
