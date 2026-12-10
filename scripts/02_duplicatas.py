"""Remove duplicatas: mesmo registro OpenAlex, mesmo DOI ou mesmo título normalizado.
Guarda em quais strings cada estudo apareceu. Saída: dados/02_unicos.csv"""
import re, sys, pandas as pd

bruto = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "dados/01_bruto.csv")
bruto["chave_titulo"] = bruto["titulo"].fillna("").str.lower().map(lambda t: re.sub(r"[^a-z0-9]", "", t))
strings = bruto.groupby("openalex")["string"].agg(lambda s: "|".join(sorted(set(s))))
u = bruto.drop_duplicates("openalex").copy()
u["strings"] = u["openalex"].map(strings)
n_id = len(u)
u = u[~(u["doi"].notna() & u["doi"].duplicated())]
n_doi = len(u)
# título igual: fica a versão com DOI e mais citada (em geral a publicada, não o preprint)
u = u.sort_values(["chave_titulo", "doi", "citacoes"], ascending=[True, True, False], na_position="last")
u = u.drop_duplicates("chave_titulo")
u = u.sort_values(["ano", "titulo"], ascending=[False, True]).reset_index(drop=True)
u.insert(0, "n", range(1, len(u) + 1))
u.drop(columns=["string", "chave_titulo"]).to_csv("dados/02_unicos.csv", index=False)
print(f"brutos {len(bruto)} | apos id {n_id} | apos doi {n_doi} | apos titulo {len(u)}")
