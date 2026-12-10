# Revisão sistemática da Fase 1 (mapeamento)

Busca feita em 26/10/2026 no OpenAlex. Resultado: 1.127 registros → 1.028 únicos → 685 após título → 557 após resumo,
mais 8 de outras fontes = **565 estudos incluídos**.

Documento com os resultados: https://claude.ai/artifact/QeDhRfg3kpQ6m3wbuCuVGr

## Como refazer

Rodar de dentro desta pasta, em ordem (Python 3 com `requests` e `pandas`):

```
python scripts/01_busca_openalex.py      # busca; sem chave de API o OpenAlex limita o volume diário
python scripts/02_duplicatas.py
python scripts/03_triagem_regras.py
python scripts/04_triagem_titulos.py     # decisões da leitura dos títulos (números de 02_unicos.csv)
python scripts/05_extracao.py            # etapa de resumo + ficha de extração + outras fontes
python scripts/07_matriz.py              # matriz vetor x tecnologia e tabelas de apoio
```

Atenção: refazer o passo 01 em outra data traz registros novos e muda a numeração `n`, o que invalida as decisões
manuais dos passos 04 e 05. Para atualizar a busca, guarde o `01_bruto.csv` atual e trie só os registros novos.

## Arquivos em `dados/`

| Arquivo | Conteúdo |
|---|---|
| `01_bruto.csv` / `01_log_busca.csv` | Registros brutos e o filtro exato de cada string |
| `02_unicos.csv` | Após remover duplicatas (coluna `n` = número usado nas decisões) |
| `03_triagem_regras.csv` / `04_triagem.csv` | Triagem por título (regra e leitura) |
| `05_ficha.csv` | Todos os registros com a decisão final e o critério |
| `05_incluidos.csv` | Os 565 incluídos, com tecnologias, vetores, bases, métricas e temas |
| `06_conferencia.csv` | Conferência manual das amostras |
| `07_*.csv` | Matriz, contagens por tecnologia e por ano, mais citados |

## Limites

Mapeamento por título e resumo, uma base só, triagem assistida por IA (Claude) ainda sem revisão humana e sem avaliação
de qualidade. As pendências estão na seção 8 do documento.
