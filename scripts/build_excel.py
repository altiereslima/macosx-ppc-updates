"""Fase 4 — Gera output/Planilha_Master_Mac_OS_X_10.0_a_10.5.xlsx a partir de catalog/.

Abas:
  Resumo             contagens por versão/decisão/status + legenda + rota limpa
  10.0 … 10.5        uma aba padronizada por versão (todas as colunas do esquema)
  Faltantes_e_Links  pacotes sem arquivo local, com link e status do link
  Inventario_Local   arquivos de raw_downloads/ (se scan_local.py já rodou)
  Validacao          problemas encontrados pelas regras inegociáveis

Links só viram hiperlink quando link_status ∈ {OK_200, ARQUIVO_PRESERVACAO};
caso contrário a célula mostra a URL como texto e o status fica PENDENTE_BUSCA.

Uso: python -I scripts/build_excel.py [--strict]
  --strict  falha (código 1) se houver qualquer ERRO de validação
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))

from maclib.common import (CAMPOS, DECISOES, INVENTORY_JSON, LINK_STATUS, OUTPUT,  # noqa: E402
                           ROOT, STATUS_AUDITORIA, VERSOES, load_all_catalogs, load_json,
                           validate_all)

OUT_FILE = OUTPUT / "Planilha_Master_Mac_OS_X_10.0_a_10.5.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1F3A5F")
HEADER_FONT = Font(bold=True, color="FFFFFF")
TITLE_FONT = Font(bold=True, size=14)
THIN = Side(style="thin", color="D0D0D0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

COLORS = {
    "INSTALAR": "C6EFCE",
    "PULAR — COMBO": "E7E6E6",
    "PULAR — SUBSTITUÍDO": "D9D9D9",
    "CONDICIONAL": "FFEB9C",
    "HISTÓRICO": "DDEBF7",
    "EXCLUIR — SERVER": "FFC7CE",
    "CONFIRMADO_ARQUIVO": "C6EFCE",
    "CONFIRMADO_DOC": "E2EFDA",
    "PENDENTE": "FCE4D6",
    "OK_200": "C6EFCE",
    "ARQUIVO_PRESERVACAO": "DDEBF7",
    "PENDENTE_BUSCA": "FCE4D6",
    "ERRO": "FFC7CE",
    "AVISO": "FFEB9C",
}
WIDTHS = {
    "id": 26, "os_version": 13, "categoria": 15, "nome_oficial": 38, "arquivo_esperado": 32,
    "arquivo_local": 32, "sha256": 20, "build_ou_versao": 14, "pre_requisitos": 28,
    "substituido_por": 24, "decisao": 21, "ordem_rota_limpa": 9, "fonte_url": 36,
    "link_status": 20, "link_verificado_em": 12, "status_auditoria": 20, "notas": 60,
}
LINK_OK = ("OK_200", "ARQUIVO_PRESERVACAO")


def style_header(ws, row: int, ncols: int):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
        cell.alignment = Alignment(wrap_text=True, vertical="center")


def add_label_formatting(ws, col_letter: str, first: int, last: int, labels):
    if last < first:
        return
    rng = f"{col_letter}{first}:{col_letter}{last}"
    for label in labels:
        ws.conditional_formatting.add(rng, CellIsRule(
            operator="equal", formula=[f'"{label}"'],
            fill=PatternFill("solid", fgColor=COLORS[label], bgColor=COLORS[label])))


def add_list_validation(ws, col_letter: str, first: int, last: int, labels):
    dv = DataValidation(type="list", formula1='"' + ",".join(labels) + '"', allow_blank=True)
    dv.error, dv.errorTitle = "Use apenas os rótulos fechados.", "Valor inválido"
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}{first}:{col_letter}{max(last, first + 200)}")


def cell_value(p: dict, campo: str):
    v = p.get(campo)
    if isinstance(v, list):
        return "; ".join(str(x) for x in v)
    if campo == "link_status" and v is None:
        return "PENDENTE_BUSCA"
    return v


def sort_key(p: dict):
    ordem = p.get("ordem_rota_limpa")
    return (0 if ordem is not None else 1, ordem if ordem is not None else 0)


def write_version_sheet(wb, ver: str, codename: str, data: dict):
    ws = wb.create_sheet(ver)
    ws.append(CAMPOS)
    style_header(ws, 1, len(CAMPOS))
    pacotes = sorted(data["pacotes"], key=sort_key)  # estável: mantém ordem do YAML no resto
    for p in pacotes:
        ws.append([cell_value(p, c) for c in CAMPOS])
        r = ws.max_row
        url_col = CAMPOS.index("fonte_url") + 1
        if p.get("fonte_url") and p.get("link_status") in LINK_OK:
            ws.cell(row=r, column=url_col).hyperlink = p["fonte_url"]
            ws.cell(row=r, column=url_col).font = Font(color="0563C1", underline="single")
        for c in range(1, len(CAMPOS) + 1):
            ws.cell(row=r, column=c).alignment = WRAP
            ws.cell(row=r, column=c).border = BORDER
    last = ws.max_row
    for i, campo in enumerate(CAMPOS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = WIDTHS.get(campo, 16)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(CAMPOS))}{max(last, 1)}"
    L = {c: get_column_letter(CAMPOS.index(c) + 1) for c in ("decisao", "status_auditoria", "link_status")}
    add_label_formatting(ws, L["decisao"], 2, last, DECISOES)
    add_label_formatting(ws, L["status_auditoria"], 2, last, STATUS_AUDITORIA)
    add_label_formatting(ws, L["link_status"], 2, last, LINK_STATUS)
    add_list_validation(ws, L["decisao"], 2, last, DECISOES)
    add_list_validation(ws, L["status_auditoria"], 2, last, STATUS_AUDITORIA)
    add_list_validation(ws, L["link_status"], 2, last, LINK_STATUS)
    if not pacotes:
        ws.cell(row=2, column=1, value=f"{ver} {codename}: catálogo ainda não modelado "
                                       f"(catalog/{ver}_{codename.lower()}.yaml)")
        ws.cell(row=2, column=1).font = Font(italic=True, color="808080")


def write_summary(ws, catalogs: dict, problems: list):
    ws.title = "Resumo"
    ws["A1"] = "Planilha Master — Mac OS X 10.0 a 10.5 (Client PPC / Universal)"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = f"Gerado em {datetime.now():%Y-%m-%d %H:%M} a partir de catalog/*.yaml"
    ws["A2"].font = Font(italic=True, color="606060")

    header = ["Versão", "Total"] + DECISOES + STATUS_AUDITORIA + \
        ["Faltam (INSTALAR)", "Faltam (CONDICIONAL)", "Links validados", "Erros", "Avisos"]
    start = 4
    for i, h in enumerate(header, start=1):
        ws.cell(row=start, column=i, value=h)
    style_header(ws, start, len(header))
    r = start
    for ver, codename in VERSOES:
        pk = catalogs[ver]["pacotes"]
        r += 1
        row = [f"{ver} {codename}", len(pk)]
        row += [sum(1 for p in pk if p["decisao"] == d) for d in DECISOES]
        row += [sum(1 for p in pk if p["status_auditoria"] == s) for s in STATUS_AUDITORIA]
        row += [sum(1 for p in pk if p["decisao"] == d and not p.get("arquivo_local"))
                for d in ("INSTALAR", "CONDICIONAL")]
        row += [sum(1 for p in pk if p.get("link_status") in LINK_OK)]
        row += [sum(1 for x in problems if x["versao"] == ver and x["nivel"] == n) for n in ("ERRO", "AVISO")]
        for i, v in enumerate(row, start=1):
            c = ws.cell(row=r, column=i, value=v)
            c.border = BORDER
    r += 1
    ws.cell(row=r, column=1, value="Total").font = Font(bold=True)
    for col in range(2, len(header) + 1):
        L = get_column_letter(col)
        c = ws.cell(row=r, column=col, value=f"=SUM({L}{start + 1}:{L}{r - 1})")
        c.font, c.border = Font(bold=True), BORDER
    ws.column_dimensions["A"].width = 16
    for col in range(2, len(header) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 13
    ws.row_dimensions[start].height = 45

    # Rota limpa
    r += 3
    ws.cell(row=r, column=1, value="Rota limpa (ordem_rota_limpa) por versão").font = Font(bold=True, size=12)
    r += 1
    for i, h in enumerate(["Versão", "Ordem", "id", "Pacote", "Decisão", "Arquivo local?", "Status"], 1):
        ws.cell(row=r, column=i, value=h)
    style_header(ws, r, 7)
    for ver, codename in VERSOES:
        rota = sorted((p for p in catalogs[ver]["pacotes"] if p.get("ordem_rota_limpa") is not None),
                      key=lambda p: p["ordem_rota_limpa"])
        for p in rota:
            r += 1
            vals = [ver, p["ordem_rota_limpa"], p["id"], p["nome_oficial"], p["decisao"],
                    "sim" if p.get("arquivo_local") else "NÃO", p["status_auditoria"]]
            for i, v in enumerate(vals, 1):
                ws.cell(row=r, column=i, value=v).border = BORDER

    # Legenda
    r += 3
    ws.cell(row=r, column=1, value="Legenda — coluna decisao").font = Font(bold=True, size=12)
    legenda = {
        "INSTALAR": "entra na rota limpa obrigatória/recomendada",
        "PULAR — COMBO": "consolidado pelo Combo Update final daquela versão",
        "PULAR — SUBSTITUÍDO": "incorporado por pacote posterior ou revisão v1.1/versão maior",
        "CONDICIONAL": "aplicativo, runtime Java/QuickTime ou driver dependente de hardware",
        "HISTÓRICO": "build de mídia revisada ou já incluído no sistema base",
        "EXCLUIR — SERVER": "pacote de Mac OS X Server encontrado por engano",
    }
    for d, txt in legenda.items():
        r += 1
        c = ws.cell(row=r, column=1, value=d)
        c.fill = PatternFill("solid", fgColor=COLORS[d])
        ws.cell(row=r, column=2, value=txt)
    ws.freeze_panes = "A5"


def write_missing(wb, catalogs: dict):
    ws = wb.create_sheet("Faltantes_e_Links")
    cols = ["prioridade", "versao", "id", "nome_oficial", "arquivo_esperado", "decisao",
            "fonte_url", "link_status", "link_verificado_em", "status_auditoria", "notas"]
    ws.append(cols)
    style_header(ws, 1, len(cols))
    prio = {"INSTALAR": 1, "CONDICIONAL": 2}
    rows = []
    for ver, _ in VERSOES:
        for p in catalogs[ver]["pacotes"]:
            if p.get("arquivo_local") or p["decisao"] == "EXCLUIR — SERVER":
                continue
            rows.append((prio.get(p["decisao"], 3), ver, p))
    rows.sort(key=lambda t: (t[0], t[1], sort_key(t[2])))
    for pr, ver, p in rows:
        ws.append([pr, ver, p["id"], p["nome_oficial"], p.get("arquivo_esperado"), p["decisao"],
                   p.get("fonte_url"), cell_value(p, "link_status"), p.get("link_verificado_em"),
                   p["status_auditoria"], p.get("notas")])
        r = ws.max_row
        if p.get("fonte_url") and p.get("link_status") in LINK_OK:
            ws.cell(row=r, column=7).hyperlink = p["fonte_url"]
            ws.cell(row=r, column=7).font = Font(color="0563C1", underline="single")
        for c in range(1, len(cols) + 1):
            ws.cell(row=r, column=c).alignment = WRAP
            ws.cell(row=r, column=c).border = BORDER
    last = ws.max_row
    for i, w in enumerate([10, 8, 26, 38, 32, 21, 40, 20, 12, 20, 60], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(last, 1)}"
    add_label_formatting(ws, "F", 2, last, DECISOES)
    add_label_formatting(ws, "H", 2, last, LINK_STATUS)
    add_label_formatting(ws, "J", 2, last, STATUS_AUDITORIA)


def write_inventory(wb):
    inv = load_json(INVENTORY_JSON, None)
    ws = wb.create_sheet("Inventario_Local")
    cols = ["arquivo", "arquivo_local", "tamanho", "sha256", "tipo", "pacotes internos",
            "versões citadas", "builds citados", "arquivos no BOM", "indícios de Server"]
    ws.append(cols)
    style_header(ws, 1, len(cols))
    if not inv:
        ws.append(["(rode scripts/scan_local.py para preencher)"])
        return
    for e in inv["itens"]:
        pk = e.get("pacotes", [])
        ws.append([e["arquivo"], e["arquivo_local"], e["tamanho"], e["sha256"], e["tipo"],
                   " | ".join(p["caminho_interno"] for p in pk),
                   ", ".join(sorted({v for p in pk for v in p["versoes_citadas"]})),
                   ", ".join(sorted({b for p in pk for b in p["builds_citados"]})),
                   sum(b.get("arquivos", 0) for p in pk for b in p["bom"]),
                   " | ".join(e.get("server_indicios", []))])
    for i, w in enumerate([34, 40, 14, 66, 11, 50, 24, 24, 12, 50], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:J{ws.max_row}"


def write_validation(wb, problems: list):
    ws = wb.create_sheet("Validacao")
    ws.append(["nivel", "versao", "id", "mensagem"])
    style_header(ws, 1, 4)
    for x in problems:
        ws.append([x["nivel"], x["versao"], x["id"], x["mensagem"]])
    if not problems:
        ws.append(["OK", "", "", "Nenhum problema encontrado pelas regras de validação."])
    for i, w in enumerate([8, 8, 30, 110], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.auto_filter.ref = f"A1:D{ws.max_row}"
    add_label_formatting(ws, "A", 2, ws.max_row, ["ERRO", "AVISO"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    catalogs = load_all_catalogs()
    problems = validate_all(catalogs)
    erros = [p for p in problems if p["nivel"] == "ERRO"]
    for p in problems:
        print(f"{p['nivel']:<5} {p['versao']:<5} {p['id']:<30} {p['mensagem']}")
    if erros and args.strict:
        print(f"{len(erros)} erro(s) de validação; planilha NÃO gerada (--strict).")
        return 1

    wb = Workbook()
    write_summary(wb.active, catalogs, problems)
    for ver, codename in VERSOES:
        write_version_sheet(wb, ver, codename, catalogs[ver])
    write_missing(wb, catalogs)
    write_inventory(wb)
    write_validation(wb, problems)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    wb.save(OUT_FILE)
    total = sum(len(c["pacotes"]) for c in catalogs.values())
    print(f"{total} pacote(s), {len(erros)} erro(s), {len(problems) - len(erros)} aviso(s) "
          f"-> {OUT_FILE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
