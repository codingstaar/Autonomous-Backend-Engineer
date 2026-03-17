def create_file(path: str, content: str):
    """
    Creates a file with the specified content at the given path.
    """
    with open(path, 'w') as f:
        f.write(content)
    print(f"Created file: {path}")
