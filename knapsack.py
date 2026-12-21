import time  # To time how fast
import psutil  # To measure memory (like how much space it uses)
import os
from typing import List, Tuple

process = psutil.Process(os.getpid())

def memory_usage():
    return process.memory_info().rss / 1024 / 1024  # In MB, like counting blocks

class Toy:  # Each toy
    def __init__(self, size: int, points: int, number: int):
        self.size = size
        self.points = points
        self.number = number
        self.awesomeness = points / size if size > 0 else 0  # How good per size

    def __lt__(self, other):
        return self.awesomeness > other.awesomeness  # Sort best first

# Way 1: Greedy – Quick guess, pick best awesomeness first (but allows breaking, for fun comparison)
def quick_guess(sizes: List[int], points: List[int], max_size: int) -> Tuple[int, List[float]]:
    toys = [Toy(sizes[i], points[i], i) for i in range(len(sizes))]
    toys.sort()  # Best first
    total_points = 0
    picked = [0.0] * len(sizes)
    space_left = max_size
    for toy in toys:
        if space_left >= toy.size:
            picked[toy.number] = 1.0
            total_points += toy.points
            space_left -= toy.size
        else:
            piece = space_left / toy.size
            picked[toy.number] = piece
            total_points += piece * toy.points
            break
    return int(total_points), picked

# Way 2: DP – Smart chart, like a treasure map grid
def smart_chart(sizes: List[int], points: List[int], max_size: int) -> Tuple[int, List[int], float, float]:
    start_time = time.perf_counter()
    start_mem = memory_usage()
    
    num_toys = len(sizes)
    chart = [[0] * (max_size + 1) for _ in range(num_toys + 1)]  # Big grid
    
    for i in range(1, num_toys + 1):
        for s in range(max_size + 1):
            if sizes[i-1] <= s:
                chart[i][s] = max(chart[i-1][s], chart[i-1][s - sizes[i-1]] + points[i-1])
            else:
                chart[i][s] = chart[i-1][s]
    
    # Find which toys
    picked = [0] * num_toys
    s = max_size
    for i in range(num_toys, 0, -1):
        if chart[i][s] != chart[i-1][s]:
            picked[i-1] = 1
            s -= sizes[i-1]
    
    time_used = time.perf_counter() - start_time
    mem_used = memory_usage() - start_mem
    return chart[num_toys][max_size], picked, time_used, mem_used

# Way 3: Branch & Bound – Clever tree, like choosing paths in a maze, skip bad ones
class Path:
    def __init__(self, step: int, points: int, size: int, guess_max: float):
        self.step = step
        self.points = points
        self.size = size
        self.guess_max = guess_max

    def __lt__(self, other):
        return self.guess_max > other.guess_max  # Best guess first

def guess_future(path: Path, toys: List[Toy], max_size: int, num_toys: int) -> float:
    if path.size >= max_size:
        return 0
    total = path.points
    current_size = path.size
    j = path.step + 1
    while j < num_toys and current_size + toys[j].size <= max_size:
        current_size += toys[j].size
        total += toys[j].points
        j += 1
    if j < num_toys:
        total += (max_size - current_size) * toys[j].awesomeness
    return total

import heapq  # For priority line

def clever_maze(sizes: List[int], points: List[int], max_size: int) -> Tuple[int, List[int], float, float]:
    start_time = time.perf_counter()
    start_mem = memory_usage()
    
    toys = [Toy(sizes[i], points[i], i) for i in range(len(sizes))]
    toys.sort()  # Best first
    num_toys = len(toys)
    
    line = []  # Queue of paths
    start_path = Path(-1, 0, 0, 0)
    start_path.guess_max = guess_future(start_path, toys, max_size, num_toys)
    heapq.heappush(line, start_path)
    
    best_points = 0
    
    while line:
        path = heapq.heappop(line)
        
        if path.guess_max <= best_points:
            continue
        
        if path.step == num_toys - 1:
            continue
        
        next_step = path.step + 1
        
        # Try taking the toy
        if path.size + toys[next_step].size <= max_size:
            new_points = path.points + toys[next_step].points
            new_size = path.size + toys[next_step].size
            new_path = Path(next_step, new_points, new_size, 0)
            if new_points > best_points:
                best_points = new_points
            new_path.guess_max = guess_future(new_path, toys, max_size, num_toys)
            if new_path.guess_max > best_points:
                heapq.heappush(line, new_path)
        
        # Try skipping
        skip_path = Path(next_step, path.points, path.size, 0)
        skip_path.guess_max = guess_future(skip_path, toys, max_size, num_toys)
        if skip_path.guess_max > best_points:
            heapq.heappush(line, skip_path)
    
    # Use smart_chart to find which toys (easy way)
    best, picked, _, _ = smart_chart(sizes, points, max_size)
    
    time_used = time.perf_counter() - start_time
    mem_used = memory_usage() - start_mem
    return best_points, picked, time_used, mem_used

def super_hero(sizes, points, max_size):
    num_toys = len(sizes)
    if num_toys * max_size <= 5000:  # Small? Use DP
        return smart_chart(sizes, points, max_size)[:2]
    elif num_toys <= 30:  # Medium? Use B&B
        return clever_maze(sizes, points, max_size)[:2]
    else:  # Big? Use Greedy
        return quick_guess(sizes, points, max_size)