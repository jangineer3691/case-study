

import os
from pathlib import Path
import pandas as pd
import re

get_level = lambda root, path: root.replace(path, "").count(os.sep)

def walk_dir(path):
    names = []
    parents = []
    
    # Add root element
    names.append(os.path.basename(path))
    parents.append(None)  # Root has no parent
    
    for root, dirs, files in os.walk(path):
        level = root.replace(path, "").count(os.sep)
        indent = "  " * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = "  " * (level + 1)
        
        # Add directories
        for d in dirs:
            dir_name = os.path.basename(os.path.join(root, d))
            names.append(dir_name)
            parents.append(os.path.basename(root))
        
        # Add files
        for f in files:
            print(f"{subindent}{f}")
            names.append(f)
            parents.append(os.path.basename(root))


def list_dir(path):

    path = Path(path)
    elements = list(path.iterdir())
    return elements

def list_files(path):
    return [ "/".join([root,f]) for (root, dirs, files) in os.walk(path) for f in files ]

def list_dirs(path):
    return [ "/".join([root,d]) for (root, dirs, files) in os.walk(path) for d in dirs ]


def get_files(path) -> pd.DataFrame:
    files = []
    for root, dirs, files_in_dir in os.walk(path):
        for f in files_in_dir:
            files.append([
                f,
                root,
                "/".join([root.replace(path, ""), f]),
                get_level(root, path),
                os.path.basename(root) if get_level(root, path) > 0 else "",
                os.path.getsize(os.path.join(root, f)),
                os.path.splitext(f)[1],
                os.path.join(root, f),
                
            ])
    df = pd.DataFrame(files, columns=[ 'name', 'root', 'handle','level','parent', 'size', 'extension','path'])
    return df

def get_directories(path) -> pd.DataFrame:
    directories = []
    for root, dirs, files in os.walk(path):
        for d in dirs:
            directories.append([
                d,
                root,
                root.replace(path, ""),
                get_level(root, path),
                os.path.basename(root) if get_level(root, path) > 0 else "",
                os.path.getsize(os.path.join(root, d)),
                len(os.listdir(os.path.join(root, d))),
                os.path.join(root, d)
                ])
    df = pd.DataFrame(directories, columns=['name', 'root','handle', 'level', 'parent', 'size','count','path'])
    return df