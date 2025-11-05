# Copyright (c) 2024 Rajesh
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Path validation and normalization utilities."""

from pathlib import Path

from ..config import config
from ..exceptions import FileNotFoundError as DocxFileNotFoundError
from ..exceptions import FileSizeExceededError, InvalidPathError


def normalize_path(file_path: str) -> Path:
    """Normalize and validate a file path."""
    try:
        path = Path(file_path)

        # If relative path, resolve from home directory instead of cwd
        # This prevents issues when MCP server is run from read-only locations
        if not path.is_absolute():
            path = Path.home() / path

        path = path.resolve()
    except Exception as e:
        raise InvalidPathError(file_path, str(e))

    # Check for null bytes (common injection technique)
    if "\x00" in file_path:
        raise InvalidPathError(file_path, "Path contains null bytes")

    # Ensure path doesn't escape allowed directories
    try:
        # For relative paths, allow home directory and subdirectories
        if not Path(file_path).is_absolute():
            home = Path.home()
            if path.is_relative_to(home):
                return path

        # If no specific documents/templates dirs configured, use project dir
        allowed_dirs = [config.project_dir.resolve()]
        if config.documents_dir:
            allowed_dirs.append(config.documents_dir.resolve())
        if config.templates_dir:
            allowed_dirs.append(config.templates_dir.resolve())

        # Check if path is within an allowed directory
        is_allowed = any(
            path.is_relative_to(allowed_dir) for allowed_dir in allowed_dirs
        )

        if not is_allowed and not config.allow_unsafe_paths:
            raise InvalidPathError(
                file_path,
                "Path is outside allowed directories",
            )
    except ValueError:
        # Path.is_relative_to raises ValueError if paths are on different drives (Windows)
        if not config.allow_unsafe_paths:
            raise InvalidPathError(file_path, "Path is outside allowed directories")

    return path


def validate_file_path(file_path: str) -> Path:
    """Validate that a file path exists and is accessible."""
    path = normalize_path(file_path)

    # Check if file exists
    if not path.exists():
        raise DocxFileNotFoundError(str(path))

    # Check if it's a file (not directory)
    if not path.is_file():
        raise InvalidPathError(file_path, "Path is not a file")

    # Check file size
    file_size = path.stat().st_size
    if file_size > config.max_file_size:
        raise FileSizeExceededError(file_path, file_size, config.max_file_size)

    return path


def validate_docx_file(file_path: str) -> Path:
    """Validate that a file is a valid docx/doc file."""
    path = validate_file_path(file_path)

    # Check file extension
    extension = path.suffix.lower()
    if extension not in config.allowed_extensions:
        raise InvalidPathError(
            file_path,
            f"File must be .docx, .doc, .dotx, or .dot (got {extension})",
        )

    return path


def ensure_parent_dir_exists(file_path: str) -> Path:
    """Ensure parent directory exists for a file path."""
    path = normalize_path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_safe_file_info(file_path: str) -> dict:
    """Get safe file information (no sensitive data)."""
    path = validate_file_path(file_path)

    stat_info = path.stat()
    return {
        "filename": path.name,
        "size_bytes": stat_info.st_size,
        "modified_time": stat_info.st_mtime,
        "is_file": path.is_file(),
        "extension": path.suffix.lower(),
    }
