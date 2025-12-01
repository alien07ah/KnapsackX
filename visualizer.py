import pandas as pd
import matplotlib.pyplot as plt

table = pd.read_csv("results/race_scores.csv")

plt.figure(figsize=(10, 6))

plt.subplot(2, 1, 1)
plt.plot(table['Toys'], table['DP Time'], 'o-', label='Smart Chart (DP)')
plt.plot(table['Toys'], table['B&B Time'], 's-', label='Clever Maze (B&B)')
plt.xlabel('Number of Toys')
plt.ylabel('Time (seconds)')
plt.title('Who is Faster?')
plt.legend()

plt.subplot(2, 1, 2)
plt.plot(table['Toys'], table['DP Points'], 'o-', label='DP Points')
plt.plot(table['Toys'], table['B&B Points'], 's-', label='B&B Points')
plt.plot(table['Toys'], table['Greedy Points'], 'd--', label='Greedy Points')
plt.xlabel('Number of Toys')
plt.ylabel('Points')
plt.title('Who Gets More Points?')
plt.legend()

plt.tight_layout()
plt.savefig("results/fun_graphs.png")
plt.show()