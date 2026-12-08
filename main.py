from decimal import Decimal
import time
import csv

import pg8000.native

con = pg8000.native.Connection("postgres", password="password")

def calc_python():
    results = con.run("SELECT deal.name, deal.value, commission.rate FROM deal join commission on deal.id = commission.deal_id order by deal.id")

    start = time.perf_counter() 
    payouts = [(name, Decimal(value)*rate) for name,value,rate in results]
    end = time.perf_counter()
    print(f"Elapsed: {end - start:.4f} seconds")
    return payouts

def calc_postgres():
    start = time.perf_counter() 
    results = con.run("SELECT deal.name, deal.value*commission.rate from deal join commission on deal.id = commission.deal_id order by deal.id")
    end = time.perf_counter()
    print(f"Elapsed: {end - start:.4f} seconds")
    return results

def main():
    print("Caculating")
    python_results = calc_python()
    for name,amount in python_results[0:1]:
        print(f"Deal {name}: Commission {amount}")
    
    pg_results = calc_postgres()
    for name,amount in pg_results[0:1]:
            print(f"Deal {name}: Commission {amount}")

    results = con.run("SELECT deal.name, deal.value, commission.rate FROM deal join commission on deal.id = commission.deal_id order by deal.id");
    with open('deals.csv', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        for r in results:
             writer.writerow([r[0], r[1], r[2]])
             

if __name__ == "__main__":
    main()