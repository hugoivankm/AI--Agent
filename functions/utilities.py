from pathlib import Path

def normalize_path(p):
    if not isinstance(p, (str, Path)):
        return None
    path_str = str(p).strip()
    if not path_str:
        return None    
    return Path(path_str).resolve()

def is_in_dir(base, target):
    if not base or not target:
        return False
    
    base_path = normalize_path(base)
    target_path = normalize_path(target)
    
    if not base_path or not target:
        return False
    
    return base_path == target_path or target_path.is_relative_to(base_path)

def get_parent_child_paths(parent_dir, child):
    if not parent_dir or not child:
        return None
    try:
        parent_path = normalize_path(parent_dir)
        child_target = normalize_path(Path(parent_path) / child)
        
        if not is_in_dir(parent_dir, child_target):
            return None
        
        return {"parent": parent_dir, "child": child_target}
    except Exception:
        return None

