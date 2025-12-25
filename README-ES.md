# Calculadora de costo de refinamiento con Cadenas de Markov

Este repositorio modela el refinamiento en Ragnarok Online como una **cadena de Markov absorbente** para estimar:
- Probabilidad de éxito y de rotura
- Número esperado de visitas/intentos por nivel de refinamiento
- Costo esperado (minerales + BSB + pérdida del ítem) bajo distintas estrategias de BSB

**Nota**: Esta calculadora se basa en las reglas y probabilidades del servidor **LATAM Ragnarok Online**. Otros servidores pueden tener reglas y tasas de refinamiento diferentes.

Para la explicación/teoría, consulta `EXPLICACAO.md`.

## Probabilidades de Refinamiento (Evento)

Las siguientes probabilidades se utilizan en el análisis (considerando un evento de refinamiento):

| Nivel | Tasa de Éxito | Fallo (Rotura/Retroceso) |
| :--- | :--- | :--- |
| +4 → +5 | 95% | 5% (Rotura) |
| +5 → +6 | 80% | 20% (Rotura) |
| +6 → +7 | 80% | 20% (Rotura) |
| +7 → +8 | 60% | 40% (Retroceso) |
| +8 → +9 | 50% | 50% (Retroceso) |
| +9 → +10 | 35% | 65% (Retroceso) |
| +10 → +11 | 20% | 80% (Retroceso) |
| +11 → +12 | 20% | 80% (Retroceso) |

## Qué imprime la calculadora (y cómo interpretarlo)

Al ejecutar un script, verás resultados por escenario (por ejemplo: “No BSB”, “BSB7”, “BSB8+9”, etc.). Los campos clave:

- **Success rate**: probabilidad de alcanzar el objetivo (+10 o +12) empezando desde +4.
- **Break rate**: probabilidad de romper el ítem antes de llegar al objetivo.
- **Expected visits**: número esperado de veces que el proceso visita cada estado transitorio (p. ej. S7, S8, S9). Piénsalo como “intentos esperados en ese nivel”.
- **Ore cost**: costo esperado en minerales (visitas esperadas × precio del mineral por tramo).
- **BSB cost / BSB units**: costo esperado en zeny y unidades esperadas de BSB consumidas (visitas esperadas × unidades por nivel × precio unitario).
- **Item loss (expected)**: `break_rate × ITEM_COST`.
- **Total / Attempt**: costo esperado de una ejecución completa empezando en +4 y terminando en absorción (éxito o rotura).
- **Cost per success**: la métrica principal.
  - Se calcula como `total_cost_per_attempt / success_rate`.
  - Responde: “¿Cuánto espero gastar para obtener un ítem +10/+12 exitoso?”

Recomendación: compara primero por **Cost per success** y luego mira **BSB units** y **Success/Break rate** para entender la causa.

## Limitaciones / cómo adaptar

Este es un modelo simplificado.

- Asume que el proceso siempre termina en éxito o rotura (no modela “se acabaron los materiales”).
- Usa probabilidades fijas (evento/no evento, tipo de ítem y reglas del servidor deben reflejarse editando probabilidades).
- Costos simplificados:
  - Se ignora la tarifa del NPC (suele ser menor que ítem/BSB/minerales).
  - Los precios de mercado se consideran constantes.

Cómo adaptar:
- Ajusta **precios** al inicio de los scripts.
- Ajusta **probabilidades** dentro de `create_transition_matrix(...)` (o en los scripts de refinamiento, si los usas).
- Añade/elimina **escenarios** modificando el diccionario `scenarios`.

## Cómo ejecutar (rápido)

Requisitos:
- Python 3.10+ recomendado
- `numpy`

Instalar dependencia:

```bash
pip install numpy
```

Ejecutar análisis hasta +10:

```bash
python cost-analysis-10.py
```

Ejecutar análisis hasta +12:

```bash
python cost-analysis-12.py
```

Consejo: ajusta `ITEM_COST`, costos de minerales y `BSB_UNIT_COST` para que coincidan con tu mercado.
