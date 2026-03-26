

def load_markdown(path: str) -> str:
    with open(path, "r") as f:
        return f.read()