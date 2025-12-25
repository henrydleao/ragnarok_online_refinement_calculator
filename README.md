# Markov refinement cost calculator

This repo models Ragnarok Online refinement as an **absorbing Markov chain** to estimate:
- Success and break probabilities
- Expected number of visits/attempts per refine level
- Expected cost (ores + BSB + item loss) under different BSB strategies

**Note**: This calculator is based on the rules and probabilities of the **LATAM Ragnarok Online Server**. Other servers may have different refinement rules and rates.

If you want the theory/explanation, see `EXPLICACAO.md`.

## Refinement Probabilities (Event)

The following probabilities are used in the analysis (considering a refinement event):

| Level | Success Rate | Fail (Break/Backtrack) |
| :--- | :--- | :--- |
| +4 → +5 | 95% | 5% (Break) |
| +5 → +6 | 80% | 20% (Break) |
| +6 → +7 | 80% | 20% (Break) |
| +7 → +8 | 60% | 40% (Backtrack) |
| +8 → +9 | 50% | 50% (Backtrack) |
| +9 → +10 | 35% | 65% (Backtrack) |
| +10 → +11 | 20% | 80% (Backtrack) |
| +11 → +12 | 20% | 80% (Backtrack) |

## Configuration (`config.json`)

You can customize prices and probabilities in `config.json`.

### Prices
- `item_cost`: Cost of the base item (Weapon or Armor) at +0 or +4.
- `ore_cost_low`: Cost of **Refined Ore** (e.g., Enriched Oridecon/Elunium) used for levels +4 to +6.
- `ore_cost_mid`: Cost of **Perfect Ore** (e.g., Perfect Oridecon/Elunium) used for levels +7 to +9.
- `ore_cost_high`: Cost of **High-Grade Ore** (e.g., Perfect Bradium/Carnium) used for levels +10 to +12.
- `bsb_unit_cost`: Cost of one Blacksmith Blessing (BSB) ticket.

### Other settings
- `bsb_quantity`: How many BSBs are required for each level attempt.
- `transitions`: Success and failure rates for each level.

## What the calculator prints (and how to interpret)

When you run an analysis script, it prints results per scenario (e.g., “No BSB”, “BSB7”, “BSB8+9”, etc.).

### Sample Output
```text
1. BSB10        - Cost per Success: 460,976,269 zenny
   Success Rate: 40.15% | Break Rate: 59.85%
   Ore Cost:         42,406,321 zenny
   BSB Cost:        133,702,642 zenny (36.14 units)
   Item Loss:         8,977,358 zenny (expected)
   Total/Attempt:   185,086,321 zenny
```

### Key Fields

- **Success rate**: probability of reaching the target refine (+10 or +12), starting from +4.
- **Break rate**: probability of breaking before reaching the target.
- **Expected visits**: expected number of times the process is in each transient state (e.g., S7, S8, S9). Think of this as “expected attempts at that refine level”.
- **Ore cost**: expected zeny spent on ores (computed from expected visits × ore price per band).
- **BSB cost / BSB units**: expected zeny and expected number of BSB units consumed (expected visits × BSB units per level × BSB unit price).
- **Item loss (expected)**: `break_rate × ITEM_COST`.
- **Total / Attempt**: expected cost of one full run starting at +4 until absorbing (success or break).
- **Cost per success**: the main comparison metric.
  - Computed as `total_cost_per_attempt / success_rate`.
  - This answers: “How much zeny do I expect to spend to end up with one successful +10/+12 item?”

Recommendation: compare strategies using **Cost per success** first, then look at **BSB units** and **Success/Break rates** to understand why it wins.

## Limitations / how to adapt

This is a simplified model.

- Assumes the process always ends in success or break (no “ran out of ores/BSB” constraint).
- Uses fixed transition probabilities (event/non-event, item type, server rules must be reflected by editing probabilities).
- Uses simplified costing:
  - The NPC refine fee is ignored (usually smaller than item/BSB/ore costs).
  - Market prices are assumed constant.

How to adapt:
- Edit **prices** in `config.json`.
- Edit **transition probabilities** in `config.json`.
- Add/remove **scenarios** by modifying `refinement_calculator.py` if needed.

## How to run (quick)

Prereqs:
- Python 3.10+ recommended
- `numpy`

Install dependencies:

```bash
pip install numpy
```

Run +12 analysis (default):

```bash
python refinement_calculator.py
```

Run +10 analysis:

```bash
python refinement_calculator.py --target 10
```

Run +11 analysis:

```bash
python refinement_calculator.py --target 11
```

Tip: change `ITEM_COST`, ore costs, and `BSB_UNIT_COST` in `config.json` to match your server’s market.
