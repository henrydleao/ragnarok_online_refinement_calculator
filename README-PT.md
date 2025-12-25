# Calculadora de custo de refino com Cadeias de Markov

Este repositório modela o refino no Ragnarok Online como uma **Cadeia de Markov absorvente** para estimar:
- Probabilidade de sucesso e de quebra
- Número esperado de visitas/tentativas por nível de refino
- Custo esperado (minérios + BSB + perda do item) em diferentes estratégias de uso de BSB

**Nota**: Esta calculadora é baseada nas regras e probabilidades do servidor **LATAM Ragnarok Online**. Outros servidores podem ter regras e taxas de refino diferentes.

Para a explicação/teoria, veja `EXPLICACAO.md`.

## Probabilidades de Refino (Evento)

As seguintes probabilidades são usadas na análise (considerando um evento de refino):

| Nível | Taxa de Sucesso | Falha (Quebra/Volta) |
| :--- | :--- | :--- |
| +4 → +5 | 95% | 5% (Quebra) |
| +5 → +6 | 80% | 20% (Quebra) |
| +6 → +7 | 80% | 20% (Quebra) |
| +7 → +8 | 60% | 40% (Volta) |
| +8 → +9 | 50% | 50% (Volta) |
| +9 → +10 | 35% | 65% (Volta) |
| +10 → +11 | 20% | 80% (Volta) |
| +11 → +12 | 20% | 80% (Volta) |

## O que a calculadora imprime (e como interpretar)

Ao rodar um script, ele imprime resultados por cenário (ex.: “No BSB”, “BSB7”, “BSB8+9”, etc.). Os campos mais importantes:

- **Success rate**: probabilidade de chegar no refino alvo (+10 ou +12), começando do +4.
- **Break rate**: probabilidade de quebrar antes de chegar no alvo.
- **Expected visits**: número esperado de vezes que o processo visita cada estado transiente (ex.: S7, S8, S9). Pense como “tentativas esperadas naquele nível”.
- **Ore cost**: custo esperado de minérios (visitas esperadas × preço do minério por faixa).
- **BSB cost / BSB units**: custo esperado em zeny e quantidade esperada de unidades de BSB consumidas (visitas esperadas × unidades por nível × preço unitário).
- **Item loss (expected)**: `break_rate × ITEM_COST`.
- **Total / Attempt**: custo esperado de uma execução completa começando no +4 e terminando em absorção (sucesso ou quebra).
- **Cost per success**: a métrica principal de comparação.
  - Calculada como `total_cost_per_attempt / success_rate`.
  - Responde: “Quanto eu espero gastar para obter um item +10/+12 pronto?”

Recomendação: compare estratégias olhando primeiro **Cost per success**. Depois confira **BSB units** e **Success/Break rate** para entender o porquê.

## Limitações / como adaptar

Este é um modelo simplificado.

- Assume que o processo sempre termina em sucesso ou quebra (não modela “acabou minério/BSB”).
- Probabilidades de transição são fixas (evento/sem evento, tipo de item e regras do servidor precisam estar refletidos nas probabilidades).
- Custo simplificado:
  - Taxa do NPC é ignorada (normalmente menor que item/BSB/minérios).
  - Preços de mercado são tratados como constantes.

Como adaptar:
- Ajuste **preços** no topo dos scripts de análise.
- Ajuste **probabilidades** em `create_transition_matrix(...)` (ou nos scripts de refino, se você usar aqueles).
- Adicione/remova **cenários** alterando o dicionário `scenarios`.

## Como rodar (rápido)

Pré-requisitos:
- Python 3.10+ (recomendado)
- `numpy`

Instalar dependência:

```bash
pip install numpy
```

Rodar análise até +10:

```bash
python cost-analysis-10.py
```

Rodar análise até +12:

```bash
python cost-analysis-12.py
```

Dica: ajuste `ITEM_COST`, custos de minérios e `BSB_UNIT_COST` antes, para refletir seu mercado.
