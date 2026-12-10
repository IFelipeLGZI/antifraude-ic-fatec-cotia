"""Matriz vetor de fraude x tecnologia e tabelas de apoio, a partir de dados/05_incluidos.csv.
Saídas em dados/: 07_matriz.csv, 07_por_tecnologia.csv, 07_por_ano.csv, 07_mais_citados.csv"""
import pandas as pd

inc = pd.read_csv("dados/05_incluidos.csv").fillna({"tecnologias": "", "vetores": "", "bases": "", "metricas": "", "temas": ""})
TEC = ["biometria_comportamental", "device_fingerprinting", "grafos", "ml_supervisionado", "deep_learning", "xai"]
VET = ["a_engenharia_social", "b_clonagem_dispositivo", "c_account_takeover", "d_abertura_fraudulenta", "e_contas_laranja",
       "f_malware", "g_sim_swap", "h_phishing", "i_smishing", "j_vishing", "k_roubo_identidade", "l_deepfake",
       "x_cartao_transacao_generica", "y_lavagem_dinheiro"]
tem = lambda col, k: inc[col].str.split(";").map(lambda l: k in l)

m = pd.DataFrame({t: [int((tem("vetores", v) & tem("tecnologias", t)).sum()) for v in VET] for t in TEC}, index=VET)
m["total_vetor"] = [int(tem("vetores", v).sum()) for v in VET]
m.loc["total_tecnologia"] = [int(tem("tecnologias", t).sum()) for t in TEC] + [len(inc)]
m.to_csv("dados/07_matriz.csv")

linhas = []
for t in TEC:
    s = inc[tem("tecnologias", t)]
    linha = {"tecnologia": t, "estudos": len(s), "revisoes": int((s.tipo_estudo == "revisao").sum()),
             "sem_vetor_dos_12": int((s.vetores.str.replace(r"[xy]_[a-z_]+;?", "", regex=True).str.strip(";") == "").sum())}
    for k in ["acuracia", "recall", "falso_positivo", "auc", "latencia"]:
        linha["metrica_" + k] = int(s.metricas.str.contains(k).sum())
    for k in ["qp3_fraude_autorizada", "qp4_concept_drift", "qp4_tempo_real", "qp4_regulatorio", "contexto_pix_ou_instantaneo"]:
        linha[k] = int(s.temas.str.contains(k).sum())
    linhas.append(linha)
pd.DataFrame(linhas).to_csv("dados/07_por_tecnologia.csv", index=False)

pd.DataFrame({t: inc[tem("tecnologias", t)].groupby("ano").size() for t in TEC}).fillna(0).astype(int).to_csv("dados/07_por_ano.csv")

top = []
for t in TEC:
    s = inc[tem("tecnologias", t)].sort_values("citacoes", ascending=False).head(8)
    for r in s.itertuples():
        top.append({"tecnologia": t, "n": r.n, "ano": r.ano, "citacoes": r.citacoes, "tipo_estudo": r.tipo_estudo,
                    "titulo": r.titulo, "autores": r.autores, "veiculo": r.veiculo, "doi": r.doi})
pd.DataFrame(top).to_csv("dados/07_mais_citados.csv", index=False)

pd.set_option("display.width", 250)
print(m.to_string()); print(pd.DataFrame(linhas).to_string())
print("estudos com algum dos 12 vetores:", int(inc.vetores.str.contains(r"\b[a-l]_", regex=True).sum()), "de", len(inc))
print("bases:", {b: int(inc.bases.str.contains(b).sum()) for b in ["PaySim","IEEE-CIS","Cartao_europeu_ULB","Elliptic","AMLSim","BAF","YelpChi","HMOG","CMU","dados_reais"]})
