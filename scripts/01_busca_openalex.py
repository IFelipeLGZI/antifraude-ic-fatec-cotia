"""Fase 1 - busca da revisão sistemática no OpenAlex.

Roda as 7 strings do protocolo e grava os registros brutos em dados/01_bruto.csv.
Regra comum a todas: o termo de fraude fica no TÍTULO (garante que fraude é o
assunto principal), 2016-2026, inglês ou português, tipos article/review/preprint/dissertation.
"""
import csv, datetime, sys, time, requests
from pathlib import Path

FIN = '(financial OR bank OR banking OR payment OR "credit card" OR transaction OR transactions)'
STRINGS = {
    "S1_pix": ('(fraud OR scam OR scams)',
               '("instant payment" OR "instant payments" OR "real-time payment" OR "real-time payments" OR Pix)'),
    "S2_biometria": ('(fraud OR authentication OR "account takeover")',
                     f'("behavioral biometrics" OR "behavioural biometrics" OR "keystroke dynamics" OR "touch dynamics") AND {FIN}'),
    "S3_fingerprint": ('(fraud OR "account takeover" OR fingerprinting)',
                       f'("device fingerprinting" OR "browser fingerprinting" OR "device fingerprint") AND (fraud OR "risk scoring" OR "account takeover")'),
    "S4_grafos": ('(graph OR graphs) AND (fraud OR "money laundering" OR "anti-money laundering" OR mule)', FIN),
    "S5_xai": ('("explainable" OR explainability OR XAI OR SHAP OR LIME OR interpretable OR interpretability) AND (fraud OR "money laundering")', FIN),
    "S6_autorizada": ('(fraud OR scam OR scams)',
                      f'("authorized push payment" OR "APP fraud" OR "social engineering" OR "romance scam" OR vishing OR "money mule") AND {FIN}'),
    "S7_ml_dl_revisoes": ('(fraud) AND (review OR survey)',
                          f'("machine learning" OR "deep learning" OR "neural network") AND {FIN}'),
}
COMUM = "publication_year:2016-2026,language:en|pt,type:article|review|preprint|dissertation"


def abstract(inv):
    if not inv:
        return ""
    pos = {i: w for w, idx in inv.items() for i in idx}
    return " ".join(pos[i] for i in sorted(pos))


def main(saida):
    hoje = datetime.date.today().isoformat()
    linhas, log = [], []
    for nome, (titulo, resumo) in STRINGS.items():
        filtro = f"title.search:{titulo},title_and_abstract.search:{resumo},{COMUM}"
        pagina, n = 1, 0
        while pagina:
            r = requests.get("https://api.openalex.org/works", params={
                "filter": filtro, "per-page": 200, "page": pagina,
                "select": "id,doi,title,publication_year,type,language,primary_location,abstract_inverted_index,cited_by_count,open_access,authorships"})
            r.raise_for_status()
            j = r.json()
            for w in j["results"]:
                loc = w.get("primary_location") or {}
                src = (loc.get("source") or {}).get("display_name", "")
                autores = "; ".join(a["author"]["display_name"] for a in (w.get("authorships") or [])[:6])
                linhas.append({"string": nome, "openalex": w["id"], "doi": w.get("doi") or "",
                               "titulo": w.get("title") or "", "ano": w.get("publication_year"),
                               "tipo": w.get("type"), "idioma": w.get("language"), "veiculo": src,
                               "autores": autores, "citacoes": w.get("cited_by_count"),
                               "oa_url": (w.get("open_access") or {}).get("oa_url") or "",
                               "resumo": abstract(w.get("abstract_inverted_index"))})
                n += 1
            pagina = pagina + 1 if len(j["results"]) == 200 else None
            time.sleep(0.2)
        log.append((nome, n, filtro))
        print(nome, n)
    with open(saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader(); w.writerows(linhas)
    with open(Path(saida).with_name("01_log_busca.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["string", "registros", "data", "filtro_openalex"])
        for nome, n, filtro in log:
            w.writerow([nome, n, hoje, filtro])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dados/01_bruto.csv")
