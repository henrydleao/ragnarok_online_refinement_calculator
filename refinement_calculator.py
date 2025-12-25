import numpy as np
import json
import argparse
import sys

# ============================================================================
# CONFIGURATION LOADING
# ============================================================================
def load_config(config_path='config.json'):
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_path}' not found.")
        sys.exit(1)

# ============================================================================
# DYNAMIC SCENARIO GENERATION
# ============================================================================
def generate_scenarios(target_level):
    """Generate standard scenarios based on target level."""
    scenarios = {}
    
    # Always include 'No BSB'
    scenarios['No BSB'] = {'bsb_levels': []}
    
    # Generate 'BSB X+' scenarios (e.g., BSB7, BSB8, etc.)
    # We can use BSB starting from level 7 up to target_level - 1
    # (Because at target_level we are done, so we refine FROM 7, 8... up to target-1)
    start_bsb_range = range(7, target_level)
    
    for start in start_bsb_range:
        name = f"BSB{start}"
        # BSB is used for all attempts from 'start' up to 'target_level - 1'
        bsb_levels = list(range(start, target_level))
        scenarios[name] = {'bsb_levels': bsb_levels}

    # Add some common mixed strategies if relevant
    # Example: BSB7+9 (Skip 8)
    if target_level >= 10:
        scenarios['BSB7+9'] = {'bsb_levels': [7] + list(range(9, target_level))}
    
    if target_level >= 12:
        scenarios['BSB7+11'] = {'bsb_levels': [7, 11]}
        scenarios['BSB10+11'] = {'bsb_levels': [10, 11]}

    return scenarios

# ============================================================================
# MATRIX CONSTRUCTION
# ============================================================================
def create_transition_matrix(target_level, bsb_levels, config):
    """
    Create transition matrix dynamically.
    States: 4, 5, ..., target_level (Success), Break
    Indices: 0, 1, ..., target_level-4, target_level-3
    """
    start_level = 4
    num_transient = target_level - start_level  # e.g. for 10: 4,5,6,7,8,9 (6 states)
    # Total states = transient + 1 (Success) + 1 (Break)
    matrix_size = num_transient + 2
    
    P = np.zeros((matrix_size, matrix_size))
    
    # Indices for special states
    idx_success = matrix_size - 2
    idx_break = matrix_size - 1
    
    transitions = {t['level']: t for t in config['transitions']}
    
    for i in range(num_transient):
        current_level = start_level + i
        trans_data = transitions.get(current_level)
        
        if not trans_data:
            print(f"Warning: No transition data for level {current_level}")
            continue
            
        success_rate = trans_data['success_rate']
        fail_type = trans_data['fail_type']
        
        # Success transition
        # If current is 9 and target is 10: 9 -> 10 (Success state)
        if current_level + 1 == target_level:
            P[i, idx_success] = success_rate
        else:
            # Normal progression: i -> i+1
            P[i, i+1] = success_rate
            
        # Fail transition
        fail_rate = 1.0 - success_rate
        
        if fail_type == 'break':
            P[i, idx_break] = fail_rate
        elif fail_type == 'downgrade':
            if current_level in bsb_levels:
                # With BSB: Stay at current level
                P[i, i] = fail_rate
            else:
                # Without BSB: Downgrade (usually -1)
                # Map level to index: index = level - 4
                # Dest level = current_level - 1
                dest_level = current_level - 1
                dest_idx = dest_level - 4
                P[i, dest_idx] = fail_rate
                
    # Absorbing states
    P[idx_success, idx_success] = 1.0
    P[idx_break, idx_break] = 1.0
    
    return P

# ============================================================================
# COST CALCULATION
# ============================================================================
def calculate_costs(scenario_name, P, bsb_levels, target_level, config):
    prices = config['prices']
    bsb_qty_map = config['bsb_quantity']
    ore_map = config['ore_cost_mapping']
    
    start_level = 4
    num_transient = target_level - start_level
    
    # Extract Q and R
    Q = P[:num_transient, :num_transient]
    R = P[:num_transient, num_transient:]
    
    # Fundamental matrix N = (I - Q)^-1
    I = np.eye(num_transient)
    try:
        N = np.linalg.inv(I - Q)
    except np.linalg.LinAlgError:
        print(f"Error: Matrix inversion failed for scenario {scenario_name}")
        return None

    # Absorption probabilities B = N @ R
    B = N @ R
    
    # Probabilities from start state (index 0, which is +4)
    prob_success = B[0, 0] # First column of R is Success
    prob_break = B[0, 1]   # Second column of R is Break
    
    # Expected visits
    expected_visits = N[0, :]
    
    # Calculate Costs
    total_ore_cost = 0
    total_bsb_cost = 0
    bsb_units_used = 0
    
    for i in range(num_transient):
        level = start_level + i
        visits = expected_visits[i]
        
        # Ore Cost
        ore_type = ore_map.get(str(level), 'low')
        ore_price = prices[f'ore_cost_{ore_type}']
        total_ore_cost += visits * ore_price
        
        # BSB Cost
        if level in bsb_levels:
            qty = bsb_qty_map.get(str(level), 0)
            units = visits * qty
            bsb_units_used += units
            total_bsb_cost += units * prices['bsb_unit_cost']
            
    item_replacement_cost = prob_break * prices['item_cost']
    total_cost_per_attempt = total_ore_cost + total_bsb_cost + item_replacement_cost
    
    cost_per_success = float('inf')
    if prob_success > 0:
        cost_per_success = total_cost_per_attempt / prob_success
        
    return {
        'scenario': scenario_name,
        'success_rate': prob_success,
        'break_rate': prob_break,
        'expected_visits': expected_visits,
        'ore_cost': total_ore_cost,
        'bsb_cost': total_bsb_cost,
        'bsb_units': bsb_units_used,
        'item_replacement_cost': item_replacement_cost,
        'total_cost_per_attempt': total_cost_per_attempt,
        'cost_per_success': cost_per_success
    }

# ============================================================================
# MAIN
# ============================================================================
def main():
    parser = argparse.ArgumentParser(description='Ragnarok Online Refinement Cost Calculator')
    parser.add_argument('--target', type=int, choices=[10, 11, 12], default=12, help='Target refinement level (10, 11, or 12)')
    parser.add_argument('--config', type=str, default='config.json', help='Path to configuration file')
    args = parser.parse_args()
    
    config = load_config(args.config)
    target_level = args.target
    
    print("=" * 80)
    print(f"RAGNAROK ONLINE - REFINEMENT COST ANALYSIS (+4 to +{target_level})")
    print("=" * 80)
    
    scenarios = generate_scenarios(target_level)
    results = []
    
    for name, data in scenarios.items():
        bsb_levels = data['bsb_levels']
        P = create_transition_matrix(target_level, bsb_levels, config)
        res = calculate_costs(name, P, bsb_levels, target_level, config)
        if res:
            results.append(res)
            
    # Sort by cost per success
    results.sort(key=lambda x: x['cost_per_success'])
    
    print("\nRESULTS (sorted by cost per successful item):")
    print("=" * 80)
    
    for i, r in enumerate(results, 1):
        print(f"\n{i}. {r['scenario']:12} - Cost per Success: {r['cost_per_success']:,.0f} zenny")
        print(f"   Success Rate: {r['success_rate']*100:5.2f}% | Break Rate: {r['break_rate']*100:5.2f}%")
        print(f"   Ore Cost:     {r['ore_cost']:>14,.0f} zenny")
        print(f"   BSB Cost:     {r['bsb_cost']:>14,.0f} zenny ({r['bsb_units']:.2f} units)")
        print(f"   Item Loss:    {r['item_replacement_cost']:>14,.0f} zenny (expected)")
        print(f"   Total/Attempt:{r['total_cost_per_attempt']:>14,.0f} zenny")

    # Summary
    print("\n" + "=" * 80)
    best = results[0]
    print(f"BEST STRATEGY: {best['scenario']}")
    print(f"Cost: {best['cost_per_success']:,.0f} zenny")
    print("=" * 80)

if __name__ == "__main__":
    main()
