import shutil
from pathlib import Path

def main():
    build_dir = Path("src/build")
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print("Dossier 'build/' supprimé.")
    else:
        print("Déjà clean")