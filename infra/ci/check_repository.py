"""Evitar datos/secretos/binarios prohibidos antes de ejecutar CI o publicar."""

import json
from pathlib import Path, PurePosixPath
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def forbidden_path(path):
    name = PurePosixPath(path)
    if name.name == ".env.example":
        return False
    if name.name == ".env" or name.name.startswith(".env."):
        return True
    if any(part in {".venv", "venv", "env", ".pbi", ".terraform", "volumes", ".cache", "__pycache__"} for part in name.parts):
        return True
    if name.suffix.lower() in {".parquet", ".arrow", ".feather", ".pbix", ".pbit", ".abf", ".bak", ".mdf", ".ldf", ".ndf", ".pkl", ".pickle", ".joblib", ".onnx", ".pt", ".pth", ".gguf", ".safetensors", ".tfstate", ".pem", ".key", ".pfx", ".p12"}:
        return True
    if tuple(name.parts[:2]) in {("data", "raw"), ("data", "processed")}:
        return name.name not in {".gitkeep", "README.md"}
    return False


def candidate_files(root=ROOT, *, include_untracked=False):
    args = ["git", "ls-files", "-z", "--cached"]
    if include_untracked:
        args.extend(["--others", "--exclude-standard"])
    output = subprocess.run(args, cwd=root, capture_output=True, check=True).stdout.decode("utf-8")
    paths = sorted({p for p in output.split("\0") if p})
    forbidden = [p for p in paths if forbidden_path(p)]
    if forbidden:
        raise ValueError("Archivos prohibidos seguidos o candidatos: " + ", ".join(forbidden))
    result = []
    for relative in paths:
        path = root / relative
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Ruta de candidato no segura")
        if path.is_file():
            result.append(relative)
    return result


def main():
    paths = candidate_files(include_untracked=True)
    print(json.dumps({"repository_policy": "passed", "candidate_files": len(paths), "forbidden_files": 0}))


if __name__ == "__main__":
    main()
