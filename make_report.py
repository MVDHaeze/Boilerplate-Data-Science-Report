# Author: Maxime Vanden Haezevelde
import nbformat
import argparse
from pathlib import Path
from nbformat.v4 import new_notebook
import subprocess
import sys
from pypdf import PdfWriter


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate report from Jupyter notebooks"
    )
    parser.add_argument(
        "--cover",
        action="store_true",
        help="Add the file cover/cover.pdf to the final report.",
    )
    parser.add_argument(
        "--appendix",
        action="store_true",
        help="Add the notebooks in appendix to the end of the report.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    BASE_DIR = Path(__file__).resolve().parent
    REPORT_DIR = BASE_DIR / "notebooks" / "report"
    APPENDIX_DIR = BASE_DIR / "notebooks" / "appendix"
    MERGED_NB = BASE_DIR / "merged.ipynb"
    BODY_PDF = BASE_DIR / "body.pdf"
    COVER_PDF = BASE_DIR / "cover" / "cover.pdf"
    FINAL_PDF = BASE_DIR / f"{BASE_DIR.name} report.pdf"

    if args.cover and not COVER_PDF.exists():
        sys.exit(f"No cover file found")

    if args.appendix and not any(APPENDIX_DIR.iterdir()):
        sys.exit(f"No notebooks to add as appendix")

    notebooks = sorted(REPORT_DIR.glob("*.ipynb"))

    if args.cover:
        notebooks += sorted(APPENDIX_DIR.glob("*.ipynb"))

    merged_nb = new_notebook()
    merged_nb.cells = []

    for nb_file in notebooks:
        notebook = nbformat.read(nb_file, as_version=4)
        merged_nb.cells.extend(notebook.cells)

    nbformat.write(merged_nb, MERGED_NB)

    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "nbconvert",
                "--to",
                "pdf",
                "--TagRemovePreprocessor.remove_cell_tags",
                "{'hide_code'}",
                "--TagRemovePreprocessor.remove_input_tags",
                "{'remove_input'}",
                "--TagRemovePreprocessor.remove_all_outputs_tags",
                "{'remove_output'}",
                "--template",
                "latex",
                "--template-file",
                "customtemplate.tex.j2",
                str(MERGED_NB),
                "--output",
                BODY_PDF.stem,
            ],
            check=True,
        )
        writer = PdfWriter()
        pdfs = [COVER_PDF, BODY_PDF] if args.cover else [BODY_PDF]
        for pdf in pdfs:
            writer.append(str(pdf))
        writer.write(FINAL_PDF)
        writer.close()
    finally:

        MERGED_NB.unlink()
        BODY_PDF.unlink()


if __name__ == "__main__":
    main()
