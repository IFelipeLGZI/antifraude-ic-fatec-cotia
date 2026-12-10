"""Etapa de resumo + ficha de extração automática (dicionários de termos sobre título + resumo).

Para cada estudo que passou pelo título:
- E3: sem resumo na base -> fica fora, pendente de busca do texto completo;
- I1: o resumo não menciona nenhuma das 6 tecnologias -> fica fora;
- senão, é incluído e recebe as colunas da ficha: tecnologias, vetores de fraude, tipo de estudo,
  bases de dados, métricas e temas das QP3/QP4.
A classificação por termos foi conferida à mão numa amostra (ver dados/06_conferencia.csv).
Saídas: dados/05_ficha.csv (todos) e dados/05_incluidos.csv (só incluídos)."""
import re, pandas as pd

TEC = {
    "biometria_comportamental": r"behaviou?ral biometric|keystroke|touch dynamic|typing (rhythm|pattern|behaviou?r)|mouse dynamic|swipe|continuous authentication|implicit authentication",
    "device_fingerprinting": r"(device|browser|canvas|digital|web) fingerprint|fingerprinting|device (id|identif|reputation|intelligence|profil)",
    "grafos": r"\bgraphs?\b|graph-|\bgnn|subgraph|network analy|link analy|neo4j|community detection",
    "ml_supervisionado": r"machine learning|random forest|xgboost|lightgbm|catboost|gradient boost|logistic regression|decision tree|\bsvm\b|support vector|naive bayes|k-?nearest|ensemble|supervised",
    "deep_learning": r"deep learning|neural network|\blstm|\bcnn|autoencoder|transformer|\bgan\b|generative adversarial|\bgcn|graph convolution|large language model|\bllms?\b|\bgru\b|\brnn|attention mechanism|\bgnn",
    "xai": r"explainab|\bxai\b|\bshap\b|\blime\b|interpretab|counterfactual|shapley",
}
VET = {
    "a_engenharia_social": r"social engineering|\bscams?\b|psychological manipulat|authori[sz]ed push|\bapp fraud|impersonat|romance|pig.butcher|investment fraud",
    "b_clonagem_dispositivo": r"clon(ed|ing) (device|phone|app)|device clon|emulator",
    "c_account_takeover": r"account takeover|\bato\b|credential stuffing|compromised account|unauthori[sz]ed access|session hijack",
    "d_abertura_fraudulenta": r"account opening|new account fraud|application fraud|onboarding|synthetic identit|loan application|identity verification",
    "e_contas_laranja": r"\bmules?\b|mule account|money mul",
    "f_malware": r"malware|trojan|remote access",
    "g_sim_swap": r"sim.swap|sim card",
    "h_phishing": r"phishing",
    "i_smishing": r"smishing|\bsms\b",
    "j_vishing": r"vishing|voice phishing|scam call|phone (fraud|scam)|call cent",
    "k_roubo_identidade": r"identity theft|stolen identit|identity fraud",
    "l_deepfake": r"deepfake|deep fake|voice clon|synthetic voice|liveness|face spoof",
    "x_cartao_transacao_generica": r"credit card|card fraud|card transaction|transaction fraud|payment fraud",
    "y_lavagem_dinheiro": r"money laundering|\baml\b|anti-money",
}
BASES = {
    "PaySim": r"paysim", "IEEE-CIS": r"ieee-?cis", "Cartao_europeu_ULB": r"european card|ulb|kaggle credit card|credit card fraud detection dataset|284,?807",
    "Elliptic": r"elliptic", "AMLSim/IBM_AML": r"amlsim|ibm (aml|synthetic)|amlworld", "BAF": r"bank account fraud|\bbaf\b",
    "YelpChi/Amazon": r"yelp|amazon dataset|yelpchi", "CMU_keystroke": r"cmu|carnegie", "HMOG": r"hmog",
    "dados_reais_proprios": r"real-world (bank|transaction|data)|proprietary|private dataset|real bank",
}
METR = {"acuracia": r"accuracy", "precisao": r"precision", "recall": r"recall|sensitivity|detection rate",
        "f1": r"f1|f-score|f-measure", "auc": r"\bauc\b|\broc\b|area under", "falso_positivo": r"false positive|false alarm|fpr",
        "eer": r"equal error|\beer\b", "latencia": r"latency|millisecond|real-time|real time|throughput"}
TEMAS = {"qp3_fraude_autorizada": VET["a_engenharia_social"] + r"|vishing|coerc|duress",
         "qp4_concept_drift": r"concept drift|drift|evolving|non-stationar|adaptive", 
         "qp4_tempo_real": METR["latencia"], "qp4_regulatorio": r"regulat|complian|gdpr|audit|accountab",
         "contexto_pix_ou_instantaneo": r"\bpix\b|instant payment|real-time payment|\bupi\b|fednow|faster payment|sepa instant"}


# exclusões decididas na leitura do resumo durante a conferência das amostras
EXCLUSOES_RESUMO = {219: "I5 artigo conceitual, sem avaliação empírica",
                    235: "E8 fraude contábil/corporativa (identificada no resumo)"}
# registros sem resumo no OpenAlex, mas já lidos e conferidos (refs/artigos_fase1.md): texto de resumo próprio
RESUMOS_MANUAIS = {482: "review of more than 100 studies on graph neural networks for financial fraud detection, "
                        "unified taxonomy of gnn methods and deployment in production"}
# estudos conhecidos que a busca não recuperou (fora do OpenAlex ou sem 'fraud' no título): entram como outras fontes
OUTRAS_FONTES = [
    dict(titulo="A Taxonomy of Pix Fraud in Brazil: Attack Methodologies, AI-Driven Amplification, and Defensive Strategies",
         autores="Pizzolato, G. L.; Lopes, B. M.; Schepke, C.; Kreutz, D.", ano=2025, tipo="preprint", veiculo="arXiv",
         doi="https://doi.org/10.48550/arXiv.2511.20902", tecnologias="ml_supervisionado;deep_learning",
         vetores="a_engenharia_social;c_account_takeover;e_contas_laranja;l_deepfake", temas="qp3_fraude_autorizada;contexto_pix_ou_instantaneo", tipo_estudo="revisao"),
    dict(titulo="Detecção de fraudes em transações Pix com algoritmos de aprendizado de máquina",
         autores="Santos, D. C. dos", ano=2025, tipo="dissertation", veiculo="TCC, Universidade Federal do Amazonas",
         doi="https://riu.ufam.edu.br/handle/prefix/8898", tecnologias="ml_supervisionado", vetores="x_cartao_transacao_generica",
         bases="PaySim", metricas="acuracia", temas="contexto_pix_ou_instantaneo", tipo_estudo="primario"),
    dict(titulo="Arquitetura de Tempo Real e Modelo de Aprendizado de Máquina para Detecção de Fraudes de Cartão de Crédito",
         autores="Santos, R. S. et al.", ano=2023, tipo="article", veiculo="SBSeg 2023",
         doi="https://sol.sbc.org.br/index.php/sbseg/article/view/27212", tecnologias="ml_supervisionado",
         vetores="x_cartao_transacao_generica", metricas="acuracia;recall;latencia", temas="qp4_tempo_real", tipo_estudo="primario"),
    dict(titulo="Comparativo de técnicas de inteligência artificial explicável na detecção de fraudes em transações com cartão de crédito",
         autores="Lima, G. M. de; Pisani, P. H.", ano=2024, tipo="article", veiculo="Anais Estendidos do SBSeg 2024 (WTICG)",
         doi="https://doi.org/10.5753/sbseg_estendido.2024.243180", tecnologias="ml_supervisionado;xai",
         vetores="x_cartao_transacao_generica", tipo_estudo="primario"),
    dict(titulo="Turning the Tables: Biased, Imbalanced, Dynamic Tabular Datasets for ML Evaluation",
         autores="Jesus, S. et al.", ano=2022, tipo="article", veiculo="NeurIPS 2022 (Datasets and Benchmarks)",
         doi="https://github.com/feedzai/bank-account-fraud", tecnologias="ml_supervisionado",
         vetores="d_abertura_fraudulenta", bases="BAF", temas="qp4_concept_drift", tipo_estudo="primario"),
    dict(titulo="Evaluating Transfer Learning Methods on Real-World Data Streams: A Case Study in Financial Fraud Detection",
         autores="[conferir autores]", ano=2025, tipo="preprint", veiculo="arXiv", doi="https://doi.org/10.48550/arXiv.2508.02702",
         tecnologias="ml_supervisionado;deep_learning", vetores="d_abertura_fraudulenta", bases="BAF",
         temas="qp4_concept_drift", tipo_estudo="primario"),
    dict(titulo="Network analytics for anti-money laundering: a systematic literature review and experimental evaluation",
         autores="Deprez, B. et al.", ano=2024, tipo="preprint", veiculo="[conferir veículo]", doi="",
         tecnologias="grafos", vetores="y_lavagem_dinheiro", tipo_estudo="revisao"),
    dict(titulo="A Comparative Analysis of SHAP, LIME, ANCHORS, and DICE for Interpreting a Dense Neural Network in Credit Card Fraud Detection",
         autores="[conferir autores]", ano=2024, tipo="article", veiculo="[conferir veículo]", doi="",
         tecnologias="deep_learning;xai", vetores="x_cartao_transacao_generica", tipo_estudo="primario"),
]


def achar(dic, texto):
    return [k for k, p in dic.items() if re.search(p, texto)]


t = pd.read_csv("dados/04_triagem.csv")
for n, txt in RESUMOS_MANUAIS.items():
    t.loc[t["n"] == n, "resumo"] = txt + " (resumo redigido na revisão; não consta no OpenAlex)"
t["texto"] = (t["titulo"].fillna("") + " . " + t["resumo"].fillna("")).str.lower()
linhas = []
for r in t.itertuples():
    d = {"n": r.n}
    if r.decisao_titulo != "incluido":
        d["decisao_final"] = r.decisao_titulo
    elif (len(str(r.resumo)) < 200 or pd.isna(r.resumo)) and r.n not in RESUMOS_MANUAIS:
        d["decisao_final"] = "E3 sem resumo na base (pendente: buscar texto completo)"
    elif r.n in EXCLUSOES_RESUMO:
        d["decisao_final"] = EXCLUSOES_RESUMO[r.n]
    else:
        tec = achar(TEC, r.texto)
        d["decisao_final"] = "incluido" if tec else "I1 nenhuma das 6 tecnologias no resumo"
        d["tecnologias"] = ";".join(tec)
        d["vetores"] = ";".join(achar(VET, r.texto))
        d["bases"] = ";".join(achar(BASES, r.texto))
        d["metricas"] = ";".join(achar(METR, r.texto))
        d["temas"] = ";".join(achar(TEMAS, r.texto))
        d["tipo_estudo"] = "revisao" if re.search(r"review|survey|systematic|overview|state.of.the.art|mapping", str(r.titulo).lower()) else "primario"
    linhas.append(d)
f = t.drop(columns=["texto"]).merge(pd.DataFrame(linhas), on="n")
extra = pd.DataFrame(OUTRAS_FONTES)
extra.insert(0, "n", range(2001, 2001 + len(extra)))
extra["strings"] = "outras_fontes"
extra["decisao_titulo"] = "incluido"
extra["decisao_final"] = "incluido"
f = pd.concat([f, extra], ignore_index=True)
f.to_csv("dados/05_ficha.csv", index=False)
inc = f[f["decisao_final"] == "incluido"]
inc.to_csv("dados/05_incluidos.csv", index=False)
print(f["decisao_final"].value_counts().to_string())
print("\nTipos:", inc["tipo_estudo"].value_counts().to_dict())
for col, dic in [("tecnologias", TEC), ("vetores", VET), ("bases", BASES), ("temas", TEMAS)]:
    print(f"\n{col}:", {k: int(inc[col].str.contains(k, regex=False).sum()) for k in dic})
