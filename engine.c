#define _POSIX_C_SOURCE 199309L
#include <stdio.h>
#include <time.h>
#include <stdlib.h>

struct Deal {
  char name[20];
  double value;
  double rate;
};

struct Deal deals[100];
double payouts[100];

static double perf_counter(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}

double 
commission_deal(struct Deal *d) {
  return d->value * d->rate;
}

double
commission(float value, float rate) { 
  return value * rate;
}

double monte_carlo(int loops, struct Deal *deals, size_t n) {
  double total = 0;
  while(loops > 0) {
    --loops;

    for (size_t i = 0; i < n; i++) {
      double pct = (double) rand()/RAND_MAX;
      if(pct > 0.25) {
        total += commission_deal(&deals[i]);
      }
    }
  }
  return total;
}

int main(int argc, char *argv[]) {

  srand(6234);

  FILE *fp = fopen("deals.csv", "r");

  size_t n = 0;
  while(n < 100 && fscanf(fp, " %19[^,],%lf,%lf", deals[n].name, &deals[n].value, &deals[n].rate) == 3) {
    n++;
  }


  // int result = commission(100, 0.05);
  // printf("%d \n", result);
  
  // deals[0] = (struct Deal){value: 100, rate:0.05};
  // deals[1] = (struct Deal){value: 1000, rate:0.10};
  
  // struct Deal *d = deals;
  // printf("%.17f \n", commission_deal(d));
  // d++;
  // printf("%.17f \n", commission_deal(d));

  double start = perf_counter();
  for (size_t i = 0; i < n; i++) {
    payouts[i] = commission_deal(&deals[i]);
  }
  double end = perf_counter();
  printf("Elapsed: %.9f seconds\n", end - start);

  for (size_t i = 0; i < 1 && i < n; i++) {
    printf("Deal %s: Commission %.2f\n", deals[i].name, payouts[i]);
  }



  // Monte Carlo 
  start = perf_counter();

  // Just so the compiler doesn't optimize the loop away
  double total = monte_carlo(10000, deals, n);

  end = perf_counter();
  printf("Elapsed: %.9f seconds\n", end - start);
  printf("Payouts %.2f\n", total);

  start = perf_counter();

  // Just so the compiler doesn't optimize the loop away
  total = monte_carlo(10000000, deals, n);

  end = perf_counter();
  printf("Elapsed: %.9f seconds\n", end - start);
  printf("Payouts %.2f\n", total);

}