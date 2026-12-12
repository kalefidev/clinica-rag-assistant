from src.rag.loader import carregar_documentos


def test_pasta_data_traz_os_4_arquivos_e_2_paginas_do_pdf():
    docs = carregar_documentos()
    fontes = {d.metadata["source"] for d in docs}
    assert fontes == {
        "manual-procedimentos.md",
        "perguntas-frequentes.md",
        "politica-cancelamento.md",
        "preparo-exames.pdf",
    }
    paginas = sorted(d.metadata["page"] for d in docs if d.metadata["source"].endswith(".pdf"))
    assert paginas == [0, 1]


def test_ignora_extensao_desconhecida_e_preserva_acentos(tmp_path):
    (tmp_path / "a.md").write_text("ação e coração", encoding="utf-8")
    (tmp_path / "b.xyz").write_text("x", encoding="utf-8")
    docs = carregar_documentos(tmp_path)
    assert len(docs) == 1
    assert "ção" in docs[0].page_content
