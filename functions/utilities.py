from pathlib import Path


def normalize_path(p):
    """
    Normalize a path string or Path object to a resolved Path object.

    Args:
        p (str or Path): The path to normalize. Can be a string or Path object.

    Returns:
        Path or None: A resolved Path object if the input is valid, None otherwise.
                     Returns None if input is not a string/Path, is empty after stripping,
                     or if the input type is invalid.

    Examples:
        >>> normalize_path("/home/user/../user/docs")
        PosixPath('/home/user/docs')
        >>> normalize_path("  ./relative/path  ")
        PosixPath('/current/working/dir/relative/path')
        >>> normalize_path("")
        None
        >>> normalize_path(123)
        None
    """
    if not isinstance(p, (str, Path)):
        return None
    path_str = str(p).strip()

    if not path_str:
        return None
    try:
        return Path(path_str).resolve()
    except Exception:
        return None


def is_in_dir(base, target):
    """
    Check if a target path is within a base directory.

    Args:
        base (str or Path): The base directory path to check against.
        target (str or Path): The target path to check if it's within the base directory.

    Returns:
        bool: True if target is within base directory (including if they are the same),
              False otherwise. Returns False if either path is invalid or None.

    Notes:
        - Paths are normalized and resolved before comparison
        - Returns True if base and target are the same path
        - Uses Path.is_relative_to() for the containment check

    Examples:
        >>> is_in_dir("/home/user", "/home/user/documents")
        True
        >>> is_in_dir("/home/user", "/home/user")
        True
        >>> is_in_dir("/home/user", "/home/other")
        False
        >>> is_in_dir("", "/some/path")
        False
    """
    if not base or not target:
        return False

    base_path = normalize_path(base)
    target_path = normalize_path(target)

    if not base_path or not target_path:
        return False

    return base_path == target_path or target_path.is_relative_to(base_path)


def get_parent_child_paths(parent_dir, child):
    """
    Safely join a parent directory with a child path and validate the result.

    Args:
        parent_dir (str or Path): The parent directory path.
        child (str or Path): The child path to join with the parent.

    Returns:
        dict or None: A dictionary with 'parent' and 'child' keys containing the
                     normalized parent path and the resolved child path, respectively.
                     Returns None if:
                     - Either parameter is falsy/empty
                     - Path normalization fails
                     - The resulting child path is not within the parent directory
                     - Any exception occurs during processing

    Notes:
        - This function prevents directory traversal attacks by ensuring the
          resulting path stays within the parent directory
        - The child path is joined to the parent directory before validation
        - All paths are normalized and resolved before validation

    Examples:
        >>> get_parent_child_paths("/home/user", "documents/file.txt")
        {'parent': '/home/user', 'child': PosixPath('/home/user/documents/file.txt')}
        >>> get_parent_child_paths("/home/user", "../etc/passwd")
        None
        >>> get_parent_child_paths("", "file.txt")
        None
        >>> get_parent_child_paths("/home/user", "")
        None
    """
    if not parent_dir or not child:
        return None
    try:
        parent_path = normalize_path(parent_dir)
        if not parent_path:
            return None
        child_target = normalize_path(Path(parent_path) / child)

        if not is_in_dir(parent_path, child_target):
            return None

        return {"parent": parent_path, "child": child_target}
    except Exception:
        return None
