from decimal import Decimal
import time
import random

import pg8000.native

ITERATIONS = 10_000_000
RATE = 0.75
SEED = 6234

r = random.seed(SEED)

con = pg8000.native.Connection("postgres", password="password")
deals = con.run("SELECT deal.name, deal.value, commission.rate FROM deal join commission on deal.id = commission.deal_id order by deal.id")

# Seed to keep runs consistent to compare results

def calc_python():
    start = time.perf_counter()
    
    results = []
    for _ in range(ITERATIONS):
        payouts_total = 0
        value_total = 0
        for _, value, rate in deals:
            if random.random() > 0.25: # win if over .25 
                payouts_total += Decimal(value)*rate
                value_total += value
        
        results.append((value_total, payouts_total))
        
    end = time.perf_counter()
    print(f"Elapsed: {end - start:.4f} seconds")
    return results

def main():
    python_results = calc_python()
    for value, payouts in python_results[0:1]:
        print(f"Total Value ${value:,.2f}: Commissions ${payouts:,.2f}")

if __name__ == "__main__":
    main()