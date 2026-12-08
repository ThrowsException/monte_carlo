#include <chrono>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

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

double monte_carlo(int loops, const std::vector<Deal>& deals, std::mt19937_64& rng) {
  std::bernoulli_distribution wins(0.75);
  double total = 0;
  for (int l = 0; l < loops; ++l) {
    for (const auto& d : deals) {
      if (wins(rng)) total += d.commission();
    }
  }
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
  std::mt19937_64 rng(6234);

  auto payouts = timed([&] {
    std::vector<double> out;
    out.reserve(deals.size());
    for (const auto& d : deals) out.push_back(d.commission());
    return out;
  });
  if (!deals.empty()) {
    std::printf("Deal %s: Commission %.2f\n", deals[0].name.c_str(), payouts[0]);
  }

  for (int loops : {10'000, 10'000'000}) {
    double total = timed([&] { return monte_carlo(loops, deals, rng); });
    std::printf("Payouts %.2f\n", total);
  }
}
