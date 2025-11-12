# -*- coding: utf-8 -*-
"""
Coleta artigos no Google Acadêmico para o tema de detecção de furtos (shoplifting).
- Usa scholarly + ScraperAPI (opcional) para reduzir bloqueios
- NÃO usa limite fixo: pagina até acabar (ou até o Scholar bloquear)
- Filtra anos (2019–2025)
- Remove duplicados por título normalizado
- Salva CSV, JSONL e BibTeX (writer simples, sem bibtexparser)
"""

import os
import re
import csv
import json
import time
from datetime import datetime
from scholarly import scholarly, ProxyGenerator
from scholarly._proxy_generator import MaxTriesExceededException

# >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
# 1) COLOQUE SUA CHAVE AQUI (ScraperAPI)
SCRAPERAPI_TOKEN = "a79ecee9518208663005771873079830"  # ex.: "a1b2c3d4..."
# <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

# 2) Parâmetros da busca
QUERY = (
    '("detecção de furtos em loja" OR "shoplifting detection" OR "roubo de varejo" OR "retail theft") '
    'AND ("visão computacional" OR "computer vision" OR "deep learning" OR "surveillance") '
    "AND after:2019 AND before:2026"
)
YEAR_MIN = 2019
YEAR_MAX = 2025

# 3) Saídas
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
OUT_CSV   = f"resultados_scholar_{STAMP}.csv"
OUT_JSONL = f"resultados_scholar_{STAMP}.jsonl"
OUT_BIB   = f"resultados_scholar_{STAMP}.bib"


# ------------------------- utilitários ----------------------------------------
def normalize_title(title: str) -> str:
    """Normaliza para deduplicação por título."""
    if not title:
        return ""
    t = title.lower()
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"[^\w\s]", "", t)
    return t.strip()


def safe_year(bib_dict) -> int | None:
    """Extrai ano como int quando possível."""
    y = (bib_dict or {}).get("pub_year") or (bib_dict or {}).get("year")
    if isinstance(y, int):
        return y
    if isinstance(y, str) and y.isdigit():
        return int(y)
    # Às vezes vem no formato "2021/2020" ou "2021 Jan"
    if isinstance(y, str):
        m = re.search(r"(19|20)\d{2}", y)
        if m:
            return int(m.group(0))
    return None


def to_bibtex_entry(idx: int, bib: dict) -> str:
    """
    Gera uma entrada BibTeX simples (sem bibtexparser),
    lidando com autores em lista ou string.
    """
    title = bib.get("title", "Untitled")
    year = safe_year(bib) or ""
    venue = bib.get("venue") or bib.get("journal") or bib.get("citation") or ""
    # author pode vir string "A;B" ou lista ["A","B"]
    authors = bib.get("author") or bib.get("authors")
    if isinstance(authors, list):
        authors_str = " and ".join([str(a) for a in authors if a])
    else:
        # scholarly costuma retornar "A, B, C"; BibTeX espera "A and B and C"
        authors_str = re.sub(r"\s*,\s*", " and ", str(authors)) if authors else ""

    key_base = re.sub(r"[^\w]+", "", title.lower())[:40] or f"scholar_{idx}"
    key = f"{key_base}_{year}" if year else key_base

    lines = [
        f"@article{{{key},",
        f"  title = {{{title}}},",
        f"  author = {{{authors_str}}},",
        f"  year = {{{year}}},",
        f"  journal = {{{venue}}},",
        "}",
        "",
    ]
    return "\n".join(lines)


def setup_proxy() -> bool:
    """Configura proxy ScraperAPI se a chave existir; retorna True/False."""
    if not SCRAPERAPI_TOKEN or "SUA_CHAVE_SCRAPERAPI_AQUI" in SCRAPERAPI_TOKEN:
        print("ℹ️ Sem proxy ScraperAPI. Vou tentar sem proxy (pode bloquear mais cedo).")
        return False
    try:
        pg = ProxyGenerator()
        ok = pg.ScraperAPI(SCRAPERAPI_TOKEN)
        if ok:
            scholarly.use_proxy(pg)
            print("✅ Proxy ScraperAPI configurado corretamente.")
            return True
    except Exception as e:
        print(f"⚠️ Falhou ao configurar ScraperAPI: {e}")
    print("ℹ️ Prosseguindo sem proxy.")
    return False


# ---------------------------- execução ----------------------------------------
def main():
    used_proxy = setup_proxy()

    print("\n🔍 Iniciando busca com a query:")
    print(QUERY, "\n")

    seen_titles = set()
    collected = []

    start = time.time()
    idx = 0
    try:
        # A API interna da scholarly pagina automaticamente pelo iterador
        for pub in scholarly.search_pubs(QUERY):
            idx += 1

            # A cada ~40 itens, pequena pausa para reduzir bloqueio
            if idx % 40 == 0:
                time.sleep(2.0)

            bib = pub.get("bib", {})
            title = bib.get("title") or pub.get("author_pub_id") or f"sem_titulo_{idx}"
            year = safe_year(bib)

            # filtro de ano
            if year is None or not (YEAR_MIN <= year <= YEAR_MAX):
                continue

            # deduplicação por título
            norm = normalize_title(title)
            if not norm or norm in seen_titles:
                continue
            seen_titles.add(norm)

            # campos úteis
            entry = {
                "title": title,
                "year": year,
                "authors": bib.get("author") or bib.get("authors"),
                "venue": bib.get("venue") or bib.get("journal") or bib.get("citation"),
                "publisher": bib.get("publisher"),
                "eprint": bib.get("eprint"),
                "url": pub.get("pub_url") or (pub.get("eprint_url") if isinstance(pub.get("eprint_url"), str) else None),
                "cited_by": (pub.get("num_citations") or 0),
            }
            collected.append(entry)

    except MaxTriesExceededException:
        print("\n⚠️ Interrompido: Cannot Fetch from Google Scholar.")
        print("(Provável bloqueio do Scholar ou fim da paginação.)")
    except Exception as e:
        print(f"\n⚠️ Erro inesperado durante a coleta: {e}")

    # guarda apenas dentro do intervalo (segurança)
    filtered = [r for r in collected if r.get("year") and YEAR_MIN <= r["year"] <= YEAR_MAX]

    # salvar CSV
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["title", "year", "authors", "venue", "publisher", "eprint", "url", "cited_by"])
        for r in filtered:
            # autores em string para CSV
            authors = r["authors"]
            if isinstance(authors, list):
                authors = "; ".join([str(a) for a in authors])
            w.writerow([r["title"], r["year"], authors, r["venue"], r["publisher"], r["eprint"], r["url"], r["cited_by"]])

    # salvar JSONL
    with open(OUT_JSONL, "w", encoding="utf-8") as f:
        for r in filtered:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # salvar BibTeX simples
    with open(OUT_BIB, "w", encoding="utf-8") as f:
        for i, r in enumerate(filtered, 1):
            bib = {
                "title": r["title"],
                "author": r["authors"],
                "year": r["year"],
                "venue": r["venue"],
            }
            f.write(to_bibtex_entry(i, bib))

    dur = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n✅ Concluído em {dur} — total coletado: {len(filtered)}")
    print(f"• CSV:  {OUT_CSV}")
    print(f"• JSONL:{OUT_JSONL}")
    print(f"• BibTeX:{OUT_BIB}")
    if not used_proxy:
        print("ℹ️ Dica: configure a ScraperAPI (coloque sua chave) para reduzir bloqueios.")


if __name__ == "__main__":
    main()
