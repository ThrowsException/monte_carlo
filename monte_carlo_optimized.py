from decimal import Decimal
import time
import random

import pg8000.native

ITERATIONS = 10_000_000
RATE = 0.75
SEED = 6234

r = random.seed(SEED)

con = pg8000.native.Connection("postgres", password="password")
deals = con.run("SELECT deal.value, commission.rate FROM deal join commission on deal.id = commission.deal_id order by deal.id")

# Seed to keep runs consistent to compare results

def calc_python():
    start = time.perf_counter()
    commissions = [value * float(rate) for value, rate in deals]   # once, before the loop

    results = []
    for _ in range(ITERATIONS):
        payouts_total = 0.0
        for c in commissions:
            if random.random() < 0.75:
                payouts_total += c
        results.append(payouts_total)
        
    end = time.perf_counter()
    print(f"Elapsed: {end - start:.4f} seconds")
    return results

def main():
    python_results = calc_python()
    for payouts in python_results[0:1]:
        print(f"Commissions ${payouts:,.2f}")

if __name__ == "__main__":
    main()