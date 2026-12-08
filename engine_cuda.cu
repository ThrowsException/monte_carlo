#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#include <cuda_runtime.h>
#include <curand_kernel.h>
#include <thrust/device_ptr.h>
#include <thrust/reduce.h>

struct Deal {
  std::string name;
  double value;
  double rate;

  [[nodiscard]] double commission() const { return value * rate; }
};

using Clock = std::chrono::steady_clock;

std::vector<Deal> load_deals(const std::filesystem::path& path) {
  std::ifstream file(path);
  if (!file) throw std::runtime_error("cannot open " + path.string());

  std::vector<Deal> deals;
  std::string line;
  while (std::getline(file, line)) {
    std::istringstream row(line);
    Deal d;
    char comma;
    if (std::getline(row, d.name, ',') && row >> d.value >> comma >> d.rate) {
      deals.push_back(std::move(d));
    }
  }
  return deals;
}

// One thread = one Monte Carlo iteration over every deal.
__global__ void monte_carlo_kernel(const double* commissions, int n_deals, long long iterations,
                                   uint64_t seed, double* results) {
  long long i = (long long)blockIdx.x * blockDim.x + threadIdx.x;
  if (i >= iterations) return;

  curandStatePhilox4_32_10_t rng;
  curand_init(seed, i, 0, &rng);  // same seed, different sequence per thread

  double total = 0;
  for (int d = 0; d < n_deals; ++d) {
    if (curand_uniform(&rng) < 0.75f) total += commissions[d];
  }
  results[i] = total;
}

double monte_carlo(long long iterations, const std::vector<double>& commissions, uint64_t seed) {
  double* d_commissions = nullptr;
  double* d_results = nullptr;
  cudaMalloc(&d_commissions, commissions.size() * sizeof(double));
  cudaMalloc(&d_results, iterations * sizeof(double));
  cudaMemcpy(d_commissions, commissions.data(), commissions.size() * sizeof(double),
                        cudaMemcpyHostToDevice);

  const int block = 256;
  const int grid = (int)((iterations + block - 1) / block);

  // This is kind of like perf_timer
  cudaEvent_t start, stop;
  cudaEventCreate(&start);
  cudaEventCreate(&stop);

  cudaEventRecord(start);
  monte_carlo_kernel<<<grid, block>>>(d_commissions, (int)commissions.size(), iterations, seed, d_results);
  cudaGetLastError();
  cudaEventRecord(stop);
  cudaEventSynchronize(stop);

  float kernel_ms = 0;
  cudaEventElapsedTime(&kernel_ms, start, stop);
  std::printf("  kernel: %.6f seconds\n", kernel_ms / 1000.0);

  // Sum the per-iteration totals on the GPU so only one double comes back.
  thrust::device_ptr<double> results(d_results);
  double total = thrust::reduce(results, results + iterations, 0.0);

  cudaEventDestroy(start);
  cudaEventDestroy(stop);
  cudaFree(d_commissions);
  cudaFree(d_results);
  return total;
}

template <typename F>
auto timed(F&& f) {
  auto start = Clock::now();
  auto result = f();
  std::chrono::duration<double> elapsed = Clock::now() - start;
  std::printf("Elapsed: %.9f seconds\n", elapsed.count());
  return result;
}

int main() {
  const auto deals = load_deals("deals.csv");
  const uint64_t seed = 6234;

  std::vector<double> commissions;
  commissions.reserve(deals.size());
  for (const auto& d : deals) commissions.push_back(d.commission());

  cudaFree(nullptr);  // create the CUDA context up front so it isn't timed

  for (long long iterations : {10'000LL, 10'000'000LL}) {
    double total = timed([&] { return monte_carlo(iterations, commissions, seed); });
    std::printf("Payouts %.2f  (mean %.2f)\n", total, total / iterations);
  }
}
