"""Gera data/preparo-exames.pdf (2 páginas). Uso: python scripts/gerar_pdf_exemplo.py"""
from pathlib import Path

from fpdf import FPDF

SAIDA = Path(__file__).resolve().parent.parent / "data" / "preparo-exames.pdf"
AVISO = "Documento fictício para demonstração - Clínica Aurora."
RODAPE = "Conteúdo ilustrativo, não é orientação médica."

PAGINAS = [
    ("Preparo para exames de sangue", [
        "Hemograma: jejum de 8 horas. Beber água é permitido.",
        "Glicemia: jejum de 8 a 12 horas.",
        "Evite exercício intenso e bebida alcoólica nas 24 horas anteriores.",
    ]),
    ("Preparo para outros exames", [
        "Eletrocardiograma: nenhum preparo especial.",
        "Ecocardiograma: não precisa de jejum.",
        "Dermatoscopia: não use cremes nem maquiagem na área a ser examinada.",
    ]),
]

pdf = FPDF()
pdf.set_auto_page_break(auto=False)
for titulo, linhas in PAGINAS:
    pdf.add_page()
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 8, AVISO, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 12, titulo, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    for linha in linhas:
        pdf.multi_cell(0, 8, "- " + linha, new_x="LMARGIN", new_y="NEXT")
    pdf.set_y(-20)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 8, RODAPE)
pdf.output(str(SAIDA))
print(f"PDF gerado em {SAIDA}")