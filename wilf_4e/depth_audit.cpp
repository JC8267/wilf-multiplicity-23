// For the finite depth range, enumerate all parent-height multisets directly.
// For unbounded depth, test the common slope of the two affine cover budgets.
#include <algorithm>
#include <iostream>
#include <vector>

using std::vector;

long long vectors_checked = 0;
long long finite_survivors = 0;
long long ray_survivors = 0;

void check_heights(int m, int e, int q, const vector<int> &levels) {
  ++vectors_checked;
  const int d = e - 1, h = m - e, t = levels.size();
  vector<int> degree(t);
  int strong = 0, weak = 0, total = 0, loop_clique = 0;
  for (int i = 0; i < t; ++i) {
    total += levels[i];
    loop_clique += 2 * levels[i] >= q - 1;
    for (int j = i; j < t; ++j) {
      int weight = levels[i] + levels[j];
      if (weight < q - 1)
        break;
      strong += weight >= q;
      weak += weight == q - 1;
      ++degree[i];
      if (i != j)
        ++degree[j];
    }
  }
  const int edges = strong + weak;
  if (edges < h)
    return;
  if (edges == h && (loop_clique * (loop_clique - 1) > m - 1 ||
                     std::count_if(degree.begin(), degree.end(),
                                   [](int x) { return x >= 2; }) > d))
    return;
  int charge = 0, incidence = d;
  for (int i = 0; i < t; ++i) {
    charge += levels[i] * std::max(0, d - degree[i]);
    // Higher levels have a superset of the neighbours of lower levels.
    if (i < d)
      incidence += degree[i];
  }
  incidence = std::min({incidence, d + 3 * h, d + 2 * h + (edges - h) / 2});
  // At least h-strong distinct heads need a weak pair. At most rho can use one.
  const int first = std::max(0, h - strong);
  const int last = std::min(m - 2, q * m - e * (q + total) - 1);
  for (int rho = first; rho <= last; ++rho) {
    const int c = q * m - rho, max_w = e * ((c - 1) / e) - c;
    const int bound =
        2 * m * (max_w + incidence) - m * (m - 1) - 2 * (d * rho + incidence);
    if (2 * m * charge <= bound)
      ++finite_survivors;
  }
}

void enumerate(int m, int e, int q, int left, int budget, int cap,
               vector<int> &values) {
  if (!left) {
    check_heights(m, e, q, values);
    return;
  }
  for (int v = 1; v <= std::min(cap, budget - left + 1); ++v) {
    values.push_back(v);
    enumerate(m, e, q, left - 1, budget - v, v, values);
    values.pop_back();
  }
}

void check_large_depths(int m, int e, int t) {
  const int h = m - e, d = e - 1;
  for (int a = 0; a <= t; ++a)
    for (int b = 0; a + b <= t; ++b) {
      vector<int> degrees(t, a);
      std::fill(degrees.begin(), degrees.begin() + a, t);
      std::fill(degrees.begin() + a, degrees.begin() + a + b, a + b);
      int edges = 0, incidence = d, multiple = 0;
      // Count allowable pairs explicitly, including loops.
      for (int i = 0; i < t; ++i) {
        multiple += degrees[i] >= 2;
        if (i < d)
          incidence += degrees[i];
        for (int j = i; j < t; ++j)
          edges += i < a || j < a + b;
      }
      if (edges < h)
        continue;
      if (edges == h && ((a + b) * (a + b - 1) > m - 1 || multiple > d))
        continue;
      incidence = std::min({incidence, d + 3 * h, d + 2 * h + (edges - h) / 2});
      for (int r = 0; r < m - 1; ++r) {
        if (2 * m * d * (t + 1) >
            4 * m * incidence - m * (m + 1) - 2 * (d * r + incidence))
          continue;
        // Both constraints have the same slope in q. If spending grows
        // more slowly than the budget, both eventually hold. Otherwise
        // q=15 gives the smallest deficit anywhere on this ray.
        const int weight = e * (2 * a + b);
        const int q = 15;
        const int budget = 2 * (h * q - r - 1 - e * t);
        const bool at_start = weight * (q - 3) <= budget &&
                              weight * (q - 2) <= budget + e * std::min(t, r);
        if (weight < 2 * h || at_start)
          ++ray_survivors;
      }
    }
}

int main() {
  int pairs = 0;
  for (int m = 25; m <= 40; ++m)
    for (int e = (m + 3) / 4; 3 * e < m; ++e) {
      if (25 * m <= 8 * e * e + 12 * e)
        continue;
      ++pairs;
      for (int t = 1;
           2 * (e - 1) * (t + 1) <= 4 * (e - 1 + 3 * (m - e)) - m - 1; ++t) {
        check_large_depths(m, e, t);
        for (int q = 4; q <= 14; ++q) {
          vector<int> values;
          enumerate(m, e, q, t, (q * m - 1) / e - q, q - 1, values);
        }
      }
    }
  std::cout << "dimension pairs " << pairs << "\nheight vectors " << vectors_checked
            << "\nfinite survivors "
            << finite_survivors << "\nlarge-depth survivors " << ray_survivors
            << "\n";
  return pairs != 22 || finite_survivors || ray_survivors;
}
