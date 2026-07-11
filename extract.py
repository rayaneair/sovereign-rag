from pathlib import Path
from docling.document_converter import DocumentConverter

def extract_to_markdown(converter, pdf_path):
    result = converter.convert(pdf_path)
    return result.document.export_to_markdown()

if __name__ == "__main__":
    dossier_pdf = Path("data_pdf")
    dossier_md = Path("data_md")
    dossier_md.mkdir(exist_ok=True)

    converter = DocumentConverter()

    fichiers_pdf = list(dossier_pdf.glob("*.pdf"))
    print(f"{len(fichiers_pdf)} PDF à traiter\n")

    for i, pdf_path in enumerate(fichiers_pdf, start=1):
        print(f"[{i}/{len(fichiers_pdf)}] {pdf_path.name} ...", end=" ")
        try:
            markdown = extract_to_markdown(converter, pdf_path)
            fichier_sortie = dossier_md / (pdf_path.stem + ".md")
            fichier_sortie.write_text(markdown, encoding="utf-8")
            print("OK")
        except Exception as e:
            print(f"ERREUR : {e}")

    print(f"\nTerminé. Fichiers .md dans {dossier_md}/")