from decimal import Decimal
import time
import random
import numpy as np

import pg8000.native

ITERATIONS = 10_000_000
RATE = 0.75
SEED = 6234
CHUNK = 100_000

r = random.seed(SEED)

con = pg8000.native.Connection("postgres", password="password")
## removed name just to make this easier
deals = con.run("SELECT deal.value, commission.rate FROM deal join commission on deal.id = commission.deal_id order by deal.id")

# Seed to keep runs consistent to compare results

def calc_python():

    #calculate all the commissions for all deals up front
    commissions = np.array(deals, dtype=np.float64).prod(axis=1)
    rng = np.random.default_rng(SEED)
    results = np.zeros(ITERATIONS)
   
    start = time.perf_counter()

    # Chunks of 100k
    for i in range(0,ITERATIONS, CHUNK):
        """
        array([[False, False, False, ..., False, False, False],
                [ True, False, False, ...,  True, False, False],
                [ True, False, False, ..., False,  True, False],
                ...,
                [ True,  True, False, ..., False, False, False],
                [False, False, False, ...,  True,  True,  True],
                [ True,  True,  True, ..., False, False,  True]],
        """
        wins = rng.random((CHUNK, len(commissions))) < 0.75 # create a boolean matrix for this chunk that calculate deals that are 
        results[i:i + CHUNK] = wins @ commissions

    end = time.perf_counter()
    print(f"Elapsed: {end - start:.4f} seconds")
    return results

def main():
    python_results = calc_python()
    for payouts in python_results[0:1]:
        print(f"Commissions ${payouts:,.2f}")

if __name__ == "__main__":
    main()