import os

from google.genai import types

def get_files_info(working_directory, directory='.'):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if not valid_target_dir:
        return Exception(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
    if not os.path.isdir(target_dir):
        return Exception(f'Error: "{directory}" is not a directory')

    o = 'Result for current directory:\n'
    for f in os.listdir(target_dir):
        f = os.path.join(target_dir, f)
        try:
            if os.path.isfile(f):
                o += f'  - {f}: file_size={os.path.getsize(f)}, is_dir={os.path.isdir(f)}\n'
            else:
                o += f'  - {f}: file_size=128 bytes, is_dir={os.path.isdir(f)}\n'

        except:
            return f'Error: with {f}'
    return o

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
