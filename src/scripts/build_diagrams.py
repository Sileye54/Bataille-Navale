from pathlib import Path
from plantuml import PlantUML

def main():
    PLANTUML_SERVER = "https://www.plantuml.com/plantuml/png/"
    plantuml = PlantUML(url=PLANTUML_SERVER)

    SRC_DIR = Path("src/diagrammes")
    OUT_DIR = Path("src/build/diagrammes")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    puml_files = list(SRC_DIR.rglob("*.puml"))
    print(f"Trouvé {len(puml_files)} diagramme(s). Création des fichiers PNGs vers '{OUT_DIR}'...")

    for f in puml_files:
        out_file = OUT_DIR / (f.stem + ".png")
        print(f" → {f} → {out_file}")
        try:
            plantuml.processes_file(str(f), outfile=str(out_file))
        except Exception as e:
            print(f"Échec de la création de {f}: {e}")

    print("Done.")
