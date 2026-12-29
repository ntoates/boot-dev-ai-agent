import os


schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "List files and directories with their sizes and directory status.",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Relative directory path. Defaults to the working directory (.).",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        outside_error = (
            f'Error: Cannot list "{directory}" as it is outside '
            "the permitted working directory"
        )

        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return outside_error

        working_dir_real = os.path.realpath(working_dir_abs)
        target_dir_real = os.path.realpath(target_dir)
        if os.path.commonpath([working_dir_real, target_dir_real]) != working_dir_real:
            return outside_error

        if not os.path.isdir(target_dir_real):
            return f'Error: "{directory}" is not a directory'

        entries = []
        with os.scandir(target_dir_real) as items:
            for item in items:
                size = item.stat().st_size
                entries.append(
                    f"- {item.name}: file_size={size} bytes, is_dir={item.is_dir()}"
                )
        return "\n".join(entries)
    except Exception as error:
        return f"Error: {error}"
