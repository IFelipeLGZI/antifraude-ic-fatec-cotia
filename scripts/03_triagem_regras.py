"""Triagem 1: exclusões por regra no TÍTULO, reproduzíveis e com o critério anotado.
Saída: dados/03_triagem_regras.csv (coluna 'regra' vazia = segue para a leitura de título/resumo)."""
import re, pandas as pd

REGRAS = [  # (critério, padrão no título)
    ("E1 fora do setor financeiro", r"insurance|health ?care|medical|medicare|claim|telecom|tax\b|taxation|vat\b|procurement|supply chain|e-?commerce return|attendance|loyalty|click fraud|ad fraud|advertis|academic|election|energy|electricity|scientific fraud|research fraud|plagiar"),
    ("E7 restrito a criptoativos", r"blockchain|ethereum|bitcoin|crypto|defi\b|smart contract|nft"),
    ("E8 fraude contábil/corporativa", r"financial statement|accounting|annual report|corporate fraud|audit|forensic accounting|listed compan|securities|stock market|occupational|related party"),
    ("I1 sem tecnologia de detecção", r"awareness|perception|victimi[sz]ation|criminolog|legal framework|law\b|regulat(ory|ion) (framework|perspective)|customer trust|continuance intention|literacy"),
]

u = pd.read_csv("dados/02_unicos.csv")
def regra(t):
    t = str(t).lower()
    for nome, p in REGRAS:
        if re.search(p, t):
            return nome
    return ""
u["regra"] = u["titulo"].map(regra)
u.to_csv("dados/03_triagem_regras.csv", index=False)
print(u["regra"].replace("", "segue").value_counts().to_string())
