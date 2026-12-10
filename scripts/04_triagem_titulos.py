"""Triagem 2: leitura dos títulos que passaram pelas regras (feita em 26/10/2026).
Cada exclusão manual tem o número do registro (coluna n de 02_unicos.csv) e o critério.
Saída: dados/04_triagem.csv com a coluna 'decisao_titulo' (incluido / critério de exclusão)."""
import pandas as pd

EXCLUSOES = {
    "I1 sem tecnologia de detecção (estudo social, jurídico ou de vítimas)": [
        15, 18, 27, 48, 78, 81, 92, 103, 121, 139, 155, 158, 197, 210, 231, 236, 259, 282, 284, 288,
        289, 290, 292, 323, 344, 360, 363, 364, 371, 372, 373, 374, 375, 387, 388, 391, 397, 440, 442,
        454, 455, 464, 469, 490, 491, 505, 508, 529, 533, 547, 548, 557, 569, 571, 574, 575, 576, 589,
        590, 608, 609, 625, 641, 650, 651, 686, 696, 699, 700, 701, 703, 708, 724, 737, 740, 747, 750,
        752, 772, 777, 786, 793, 809, 810, 819, 825, 858, 871, 872, 893, 900, 905, 906, 913, 920, 924,
        926, 929, 949, 950, 957, 963, 986, 1000, 1001, 1018, 1024, 1027, 1028],
    "E1 fora do setor financeiro": [
        60, 64, 72, 89, 105, 322, 336, 337, 341, 466, 488, 494, 510, 642, 644, 659, 670, 679, 768, 785,
        811, 850, 868, 880, 889, 890, 923, 936, 944, 958, 960, 968, 969, 978, 981, 985, 991, 997, 1019],
    "E2 biometria apenas física": [628, 629, 836, 935, 1010],
    "E7 restrito a criptoativos": [820, 861],
    "E8 fraude contábil/corporativa": [560, 573, 621, 815, 899, 909],
    "E5/E6 nota curta, notícia ou material de divulgação": [225, 367, 873, 892, 1021],
    "E4 duplicata": [401, 646, 753, 748],
}

t = pd.read_csv("dados/03_triagem_regras.csv")
decisao = {n: c for c, ns in EXCLUSOES.items() for n in ns}
t["decisao_titulo"] = [r if isinstance(r, str) else decisao.get(n, "incluido")
                       for n, r in zip(t["n"], t["regra"])]
t.to_csv("dados/04_triagem.csv", index=False)
print(t["decisao_titulo"].value_counts().to_string())
