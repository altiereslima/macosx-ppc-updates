"""Gera output/Planilha_Master_Mac_OS_X_10.0_a_10.5.xlsx a partir de output/catalogo_unificado.json.

Fonte única de verdade: output/catalogo_unificado.json (as contagens de registros, links
oficiais Apple e mirrors verificados são calculadas a partir dele a cada execução).

Abas geradas (9):
  Resumo               Painel com fórmulas dinâmicas (SUM/COUNTIF/COUNTIFS/SUMIF) + Rota Limpa + Legenda
  10.0 .. 10.5         Uma aba padronizada por versão do Mac OS X (todos os registros do catálogo)
  Mirrors_Verificados  Lista dedicada dos mirrors verificados (Archive.org / sdfox7) com SHA-1 e coleção
  Faltantes_e_Links    Itens sem download direto (excluindo Server), ordenados por prioridade
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
CATALOG_JSON = ROOT / "output" / "catalogo_unificado.json"
OUT_XLSX = ROOT / "output" / "Planilha_Master_Mac_OS_X_10.0_a_10.5.xlsx"

VERSOES = [
    ("10.0", "10.0 Cheetah"),
    ("10.1", "10.1 Puma"),
    ("10.2", "10.2 Jaguar"),
    ("10.3", "10.3 Panther"),
    ("10.4", "10.4 Tiger"),
    ("10.5", "10.5 Leopard"),
]

DECISOES = [
    "INSTALAR",
    "PULAR — COMBO",
    "PULAR — SUBSTITUÍDO",
    "CONDICIONAL",
    "HISTÓRICO",
    "EXCLUIR — SERVER",
]

HEADER_FILL = PatternFill("solid", fgColor="1F3A5F")
SUBHEADER_FILL = PatternFill("solid", fgColor="2F5597")
TOTAL_FILL = PatternFill("solid", fgColor="D9E1F2")
ZEBRA_FILL = PatternFill("solid", fgColor="F7F9FC")

HEADER_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F3A5F")
SECTION_FONT = Font(name="Calibri", size=11, bold=True, color="1F3A5F")
SUBTITLE_FONT = Font(name="Calibri", size=10, italic=True, color="595959")
BODY_FONT = Font(name="Calibri", size=10, color="111111")
BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="111111")
LINK_FONT = Font(name="Calibri", size=10, color="0563C1", underline="single")

THIN = Side(style="thin", color="D0D7DE")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP_TOP = Alignment(wrap_text=True, vertical="top")
CENTER_MID = Alignment(horizontal="center", vertical="center", wrap_text=True)
RIGHT_TOP = Alignment(horizontal="right", vertical="top")

STATUS_COLORS = {
    "INSTALAR": "C6EFCE",
    "PULAR — COMBO": "E7E6E6",
    "PULAR — SUBSTITUÍDO": "D9D9D9",
    "CONDICIONAL": "FFEB9C",
    "HISTÓRICO": "DDEBF7",
    "EXCLUIR — SERVER": "FFC7CE",
    "apple_oficial": "C6EFCE",
    "mirror_verificado": "DDEBF7",
    "OK_200": "C6EFCE",
    "ARQUIVO_PRESERVACAO": "DDEBF7",
    "PENDENTE_BUSCA": "FCE4D6",
}


def find_items(data: dict) -> list[dict]:
    for key in ("itens", "registros", "items", "pacotes"):
        if isinstance(data.get(key), list):
            return data[key]
    for v in data.values():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return v
    raise RuntimeError("Lista de itens não encontrada em catalogo_unificado.json")


def style_header(ws, row: int, ncols: int, fill=HEADER_FILL, height: float = 28):
    ws.row_dimensions[row].height = height
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = fill
        cell.font = HEADER_FONT
        cell.border = BORDER
        cell.alignment = CENTER_MID


def apply_badge(cell, val):
    if val in STATUS_COLORS:
        cell.fill = PatternFill("solid", fgColor=STATUS_COLORS[val])


def sort_items(items: list[dict]) -> list[dict]:
    def key(it: dict):
        ord_r = it.get("ordem_rota_limpa")
        has_ord = 0 if ord_r is not None else 1
        ord_val = ord_r if ord_r is not None else 9999
        orig_rank = {"yaml_core": 0, "kb_willen_10_0_10_3": 1, "mirror_verificado": 2, "swcdn_verificado": 3}.get(
            it.get("origem") or "", 4
        )
        return (has_ord, ord_val, orig_rank, it.get("categoria") or "", it.get("id") or "")
    return sorted(items, key=key)


OS_COLS = [
    ("id", "ID", 28),
    ("ordem_rota_limpa", "Ordem", 8),
    ("categoria", "Categoria", 22),
    ("nome_oficial", "Nome Oficial", 40),
    ("versao", "Versão/Build", 15),
    ("arquitetura", "Arq.", 11),
    ("decisao", "Decisão", 21),
    ("tipo_fonte", "Tipo de Fonte", 18),
    ("status_link", "Status Link", 20),
    ("tamanho_mb", "Tamanho (MB)", 13),
    ("arquivo_destino", "Arquivo Destino", 34),
    ("url_download", "URL de Download (Direto)", 44),
    ("sha1", "SHA-1", 22),
    ("mirror_colecao", "Coleção / Origem", 22),
    ("pre_requisitos", "Pré-requisitos", 28),
    ("substituido_por", "Substituído por", 24),
    ("notas", "Notas", 55),
]


def write_os_sheet(wb: Workbook, os_code: str, items: list[dict]) -> int:
    ws = wb.create_sheet(title=os_code)
    ws.append([h for _, h, _ in OS_COLS])
    style_header(ws, 1, len(OS_COLS))

    sorted_rows = sort_items(items)
    for idx, it in enumerate(sorted_rows, start=2):
        size_b = it.get("tamanho_bytes")
        size_mb = round(size_b / 1_000_000, 2) if isinstance(size_b, (int, float)) and size_b > 0 else None
        prereq = it.get("pre_requisitos")
        if isinstance(prereq, list):
            prereq_str = "; ".join(str(x) for x in prereq)
        else:
            prereq_str = prereq or ""
        colecao = it.get("mirror_colecao") or it.get("origem") or ""
        tipo_fonte = it.get("tipo_fonte") or ("sem_link" if not it.get("download_direto") else "")

        row_vals = [
            it.get("id"),
            it.get("ordem_rota_limpa"),
            it.get("categoria"),
            it.get("nome_oficial"),
            it.get("versao"),
            it.get("arquitetura"),
            it.get("decisao"),
            tipo_fonte,
            it.get("status_link"),
            size_mb,
            it.get("arquivo_destino") or it.get("arquivo_esperado"),
            it.get("url_download") or it.get("fonte_url"),
            it.get("sha1"),
            colecao,
            prereq_str,
            it.get("substituido_por"),
            it.get("notas"),
        ]
        ws.append(row_vals)
        is_zebra = (idx % 2 == 1)
        for c in range(1, len(OS_COLS) + 1):
            cell = ws.cell(row=idx, column=c)
            cell.font = BODY_FONT
            cell.border = BORDER
            cell.alignment = WRAP_TOP
            if is_zebra:
                cell.fill = ZEBRA_FILL

        ws.cell(row=idx, column=2).alignment = CENTER_MID
        ws.cell(row=idx, column=6).alignment = CENTER_MID
        size_cell = ws.cell(row=idx, column=10)
        size_cell.alignment = RIGHT_TOP
        if size_mb is not None:
            size_cell.number_format = "#,##0.00"

        apply_badge(ws.cell(row=idx, column=7), it.get("decisao"))
        apply_badge(ws.cell(row=idx, column=8), it.get("tipo_fonte"))
        apply_badge(ws.cell(row=idx, column=9), it.get("status_link"))

        dl_url = it.get("url_download")
        if dl_url and str(dl_url).startswith(("http://", "https://")):
            url_cell = ws.cell(row=idx, column=12)
            url_cell.hyperlink = dl_url
            url_cell.font = LINK_FONT

    for i, (_, _, w) in enumerate(OS_COLS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w

    last_row = ws.max_row
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(OS_COLS))}{max(last_row, 1)}"
    return last_row


def write_mirrors_sheet(wb: Workbook, items: list[dict]):
    ws = wb.create_sheet(title="Mirrors_Verificados")
    cols = [
        ("Versão", 14),
        ("ID", 28),
        ("Categoria", 22),
        ("Nome Oficial", 38),
        ("Decisão", 21),
        ("Host", 16),
        ("Coleção", 22),
        ("Tamanho (MB)", 13),
        ("SHA-1", 42),
        ("Origem SHA-1", 18),
        ("Arquivo Destino", 32),
        ("URL de Download", 48),
        ("Notas do Mirror", 48),
    ]
    ws.append([h for h, _ in cols])
    style_header(ws, 1, len(cols))

    mirrors = [it for it in items if it.get("tipo_fonte") == "mirror_verificado"]
    mirrors.sort(key=lambda x: (x.get("os_codigo") or "", x.get("ordem_rota_limpa") or 9999, x.get("id") or ""))

    for idx, it in enumerate(mirrors, start=2):
        size_b = it.get("tamanho_bytes")
        size_mb = round(size_b / 1_000_000, 2) if isinstance(size_b, (int, float)) and size_b > 0 else None
        ws.append([
            it.get("os_nome"),
            it.get("id"),
            it.get("categoria"),
            it.get("nome_oficial"),
            it.get("decisao"),
            it.get("host_download"),
            it.get("mirror_colecao"),
            size_mb,
            it.get("sha1"),
            it.get("sha1_origem"),
            it.get("arquivo_destino"),
            it.get("url_download"),
            it.get("mirror_notas") or it.get("notas"),
        ])
        for c in range(1, len(cols) + 1):
            cell = ws.cell(row=idx, column=c)
            cell.font = BODY_FONT
            cell.border = BORDER
            cell.alignment = WRAP_TOP
            if idx % 2 == 1:
                cell.fill = ZEBRA_FILL

        apply_badge(ws.cell(row=idx, column=5), it.get("decisao"))
        sc = ws.cell(row=idx, column=8)
        sc.alignment = RIGHT_TOP
        if size_mb is not None:
            sc.number_format = "#,##0.00"

        dl = it.get("url_download")
        if dl and str(dl).startswith(("http://", "https://")):
            uc = ws.cell(row=idx, column=12)
            uc.hyperlink = dl
            uc.font = LINK_FONT

    # Total row
    tr = ws.max_row + 1
    ws.cell(row=tr, column=1, value="Total").font = BOLD_FONT
    ws.cell(row=tr, column=2, value=f"=COUNTA(B2:B{tr - 1})").font = BOLD_FONT
    ws.cell(row=tr, column=8, value=f"=SUM(H2:H{tr - 1})").font = BOLD_FONT
    ws.cell(row=tr, column=8).number_format = "#,##0.00"
    ws.cell(row=tr, column=8).alignment = RIGHT_TOP
    for c in range(1, len(cols) + 1):
        ws.cell(row=tr, column=c).fill = TOTAL_FILL
        ws.cell(row=tr, column=c).border = BORDER

    for i, (_, w) in enumerate(cols, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(tr - 1, 1)}"


def write_missing_sheet(wb: Workbook, items: list[dict]):
    ws = wb.create_sheet(title="Faltantes_e_Links")
    cols = [
        ("Prioridade", 11),
        ("Versão", 14),
        ("ID", 28),
        ("Categoria", 22),
        ("Nome Oficial", 40),
        ("Arquivo Esperado", 32),
        ("Decisão", 21),
        ("Status Link", 20),
        ("Referência / URL", 42),
        ("Notas", 55),
    ]
    ws.append([h for h, _ in cols])
    style_header(ws, 1, len(cols))

    prio_map = {"INSTALAR": 1, "CONDICIONAL": 2}
    missing = [
        it for it in items
        if not it.get("download_direto") and it.get("decisao") != "EXCLUIR — SERVER"
    ]
    missing.sort(key=lambda x: (prio_map.get(x.get("decisao"), 3), x.get("os_codigo") or "", x.get("ordem_rota_limpa") or 9999, x.get("id") or ""))

    for idx, it in enumerate(missing, start=2):
        pr = prio_map.get(it.get("decisao"), 3)
        ws.append([
            pr,
            it.get("os_nome"),
            it.get("id"),
            it.get("categoria"),
            it.get("nome_oficial"),
            it.get("arquivo_esperado"),
            it.get("decisao"),
            it.get("status_link"),
            it.get("fonte_url"),
            it.get("notas"),
        ])
        for c in range(1, len(cols) + 1):
            cell = ws.cell(row=idx, column=c)
            cell.font = BODY_FONT
            cell.border = BORDER
            cell.alignment = WRAP_TOP
            if idx % 2 == 1:
                cell.fill = ZEBRA_FILL
        ws.cell(row=idx, column=1).alignment = CENTER_MID
        apply_badge(ws.cell(row=idx, column=7), it.get("decisao"))
        apply_badge(ws.cell(row=idx, column=8), it.get("status_link"))
        ref = it.get("fonte_url")
        if ref and str(ref).startswith(("http://", "https://")):
            rc = ws.cell(row=idx, column=9)
            rc.hyperlink = ref
            rc.font = LINK_FONT

    for i, (_, w) in enumerate(cols, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(ws.max_row, 1)}"


def write_summary_sheet(ws, os_last_rows: dict[str, int], items: list[dict]):
    ws.title = "Resumo"
    ws["A1"] = "Planilha Master — Mac OS X 10.0 a 10.5 (Client PowerPC / Universal)"
    ws["A1"].font = TITLE_FONT
    n_apple = sum(1 for it in items if it.get("tipo_fonte") == "apple_oficial")
    n_mirror = sum(1 for it in items if it.get("tipo_fonte") == "mirror_verificado")
    ws["A2"] = (
        f"Sincronizada em {datetime.now():%Y-%m-%d %H:%M} a partir de output/catalogo_unificado.json "
        f"({len(items)} registros: {n_apple} links oficiais Apple + {n_mirror} mirrors verificados "
        "Archive.org/sdfox7)"
    )
    ws["A2"].font = SUBTITLE_FONT

    headers = [
        "Versão",
        "Total",
        "Apple Oficial",
        "Mirror Verif.",
        "Total Baixável",
        "Tamanho (MB)",
        "Sem Link",
        "INSTALAR",
        "PULAR — COMBO",
        "PULAR — SUBST.",
        "CONDICIONAL",
        "HISTÓRICO",
        "EXCLUIR — SERVER",
    ]
    start_row = 4
    for c, h in enumerate(headers, start=1):
        ws.cell(row=start_row, column=c, value=h)
    style_header(ws, start_row, len(headers), height=32)

    r = start_row
    for os_code, os_label in VERSOES:
        r += 1
        last = os_last_rows[os_code]
        sh = f"'{os_code}'"
        formulas = [
            os_label,
            f"=COUNTA({sh}!A2:A{last})",
            f'=COUNTIF({sh}!H2:H{last},"apple_oficial")',
            f'=COUNTIF({sh}!H2:H{last},"mirror_verificado")',
            f"=C{r}+D{r}",
            f"=SUM({sh}!J2:J{last})",
            f"=B{r}-E{r}-M{r}",
            f'=COUNTIF({sh}!G2:G{last},"INSTALAR")',
            f'=COUNTIF({sh}!G2:G{last},"PULAR — COMBO")',
            f'=COUNTIF({sh}!G2:G{last},"PULAR — SUBSTITUÍDO")',
            f'=COUNTIF({sh}!G2:G{last},"CONDICIONAL")',
            f'=COUNTIF({sh}!G2:G{last},"HISTÓRICO")',
            f'=COUNTIF({sh}!G2:G{last},"EXCLUIR — SERVER")',
        ]
        for c, val in enumerate(formulas, start=1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.font = BOLD_FONT if c == 1 else BODY_FONT
            cell.border = BORDER
            cell.alignment = RIGHT_TOP if c > 1 else WRAP_TOP
            if c == 6:
                cell.number_format = "#,##0.00"
            elif c > 1:
                cell.number_format = "#,##0"

    # Total row
    r += 1
    ws.cell(row=r, column=1, value="TOTAL").font = BOLD_FONT
    for c in range(2, len(headers) + 1):
        col_l = get_column_letter(c)
        cell = ws.cell(row=r, column=c, value=f"=SUM({col_l}{start_row + 1}:{col_l}{r - 1})")
        cell.font = BOLD_FONT
        cell.alignment = RIGHT_TOP
        cell.number_format = "#,##0.00" if c == 6 else "#,##0"
    for c in range(1, len(headers) + 1):
        ws.cell(row=r, column=c).fill = TOTAL_FILL
        ws.cell(row=r, column=c).border = BORDER

    # Rota Limpa section
    r += 3
    ws.cell(row=r, column=1, value="Rota Limpa Ordenada (ordem_rota_limpa) por Versão").font = SECTION_FONT
    r += 1
    rota_headers = ["Versão", "Ordem", "ID", "Pacote", "Decisão", "Fonte", "Tamanho (MB)", "Status Link"]
    for c, h in enumerate(rota_headers, start=1):
        ws.cell(row=r, column=c, value=h)
    style_header(ws, r, len(rota_headers), fill=SUBHEADER_FILL, height=24)

    for os_code, _ in VERSOES:
        rota = sorted(
            (it for it in items if it.get("os_codigo") == os_code and it.get("ordem_rota_limpa") is not None),
            key=lambda x: x["ordem_rota_limpa"],
        )
        for it in rota:
            r += 1
            size_b = it.get("tamanho_bytes")
            size_mb = round(size_b / 1_000_000, 2) if isinstance(size_b, (int, float)) and size_b > 0 else None
            vals = [
                os_code,
                it.get("ordem_rota_limpa"),
                it.get("id"),
                it.get("nome_oficial"),
                it.get("decisao"),
                it.get("tipo_fonte") or "sem_link",
                size_mb,
                it.get("status_link"),
            ]
            for c, val in enumerate(vals, start=1):
                cell = ws.cell(row=r, column=c, value=val)
                cell.font = BODY_FONT
                cell.border = BORDER
                cell.alignment = WRAP_TOP
            ws.cell(row=r, column=2).alignment = CENTER_MID
            if size_mb is not None:
                ws.cell(row=r, column=7).number_format = "#,##0.00"
                ws.cell(row=r, column=7).alignment = RIGHT_TOP
            apply_badge(ws.cell(row=r, column=5), it.get("decisao"))
            apply_badge(ws.cell(row=r, column=6), it.get("tipo_fonte"))
            apply_badge(ws.cell(row=r, column=8), it.get("status_link"))

    # Legenda
    r += 3
    ws.cell(row=r, column=1, value="Legenda — Decisão e Tipo de Fonte").font = SECTION_FONT
    legenda = [
        ("INSTALAR", "Entra na rota limpa obrigatória/recomendada"),
        ("PULAR — COMBO", "Consolidado pelo Combo Update final daquela versão"),
        ("PULAR — SUBSTITUÍDO", "Incorporado por pacote posterior ou revisão mais recente"),
        ("CONDICIONAL", "Aplicativo, runtime Java/QuickTime ou driver dependente de hardware"),
        ("HISTÓRICO", "Build de mídia revisada ou já incluído no sistema base"),
        ("EXCLUIR — SERVER", "Pacote exclusivo de Mac OS X Server (nunca instalar em Client)"),
        ("apple_oficial", "Download direto HTTP 200 dos servidores oficiais da Apple (prioridade máxima)"),
        ("mirror_verificado", "Fallback verificado em Archive.org ou sdfox7.com (HTTP 200 + SHA-1/tamanho)"),
    ]
    for code, desc in legenda:
        r += 1
        c1 = ws.cell(row=r, column=1, value=code)
        c1.font = BOLD_FONT
        c1.border = BORDER
        apply_badge(c1, code)
        c2 = ws.cell(row=r, column=2, value=desc)
        c2.font = BODY_FONT
        c2.border = BORDER
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)

    widths = [18, 10, 14, 14, 15, 15, 11, 13, 15, 15, 14, 12, 16]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A5"


def main():
    with open(CATALOG_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = find_items(data)

    wb = Workbook()
    ws_resumo = wb.active

    os_last_rows = {}
    for os_code, _ in VERSOES:
        os_items = [it for it in items if it.get("os_codigo") == os_code]
        os_last_rows[os_code] = write_os_sheet(wb, os_code, os_items)

    write_mirrors_sheet(wb, items)
    write_missing_sheet(wb, items)
    write_summary_sheet(ws_resumo, os_last_rows, items)

    wb.save(OUT_XLSX)
    print(f"OK: {OUT_XLSX} ({OUT_XLSX.stat().st_size} bytes) | abas: {wb.sheetnames} | itens: {len(items)}")


if __name__ == "__main__":
    main()
