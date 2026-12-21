import random
import pandas as pd
from knapsack import *

def make_toys(num_toys: int, max_size: int):
    random.seed(42)  # Same toys every time
    sizes = [random.randint(1, 30) for _ in range(num_toys)]
    points = [random.randint(1, 100) for _ in range(num_toys)]
    return sizes, points, max_size

def race_them():
    scores = []
    toy_counts = [5, 10, 15, 20]  # Start small, like baby steps
    backpack_size = 50  # Small backpack
    
    for num in toy_counts:
        print(f"Racing with {num} toys!")
        sizes, points, max_size = make_toys(num, backpack_size)
        
        # Greedy
        g_points, _ = quick_guess(sizes, points, max_size)
        
        # DP
        dp_points, _, dp_time, dp_mem = smart_chart(sizes, points, max_size)
        
        # B&B
        bb_points, _, bb_time, bb_mem = clever_maze(sizes, points, max_size)
        
        scores.append({
            'Toys': num,
            'Greedy Points': g_points,
            'DP Points': dp_points,
            'B&B Points': bb_points,
            'DP Time': round(dp_time, 4),
            'B&B Time': round(bb_time, 4),
            'DP Memory': round(dp_mem, 2),
            'B&B Memory': round(bb_mem, 2)
        })
    
    table = pd.DataFrame(scores)
    table.to_csv("results/race_scores.csv", index=False)
    print(table)
    return table

if __name__ == "__main__":
    import os
    os.makedirs("results", exist_ok=True)
    race_them()