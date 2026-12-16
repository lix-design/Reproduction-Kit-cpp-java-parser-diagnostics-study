#include <iostream>
#include <cmath>

double mean(const double data[], int n) {
    double sum = 0.0;
    for (int i = 0; i < n; ++i) {
        sum += data[i];
    }
    return sum / n;
}

double variance(const double data[], int n) {
    double m = mean(data, n);
    double acc = 0.0;
    for (int i = 0; i < n; ++i) {
        double d = data[i] - m;
        acc += d * d;
    }
    return acc / (n - 1);
}

void multiply(const double a[2][2], const double b[2][2], double out[2][2]) {
    for (int i = 0; i < 2; ++i) {
        for (int j = 0; j < 2; ++j) {
            out[i][j] = 0.0;
            for (int k = 0; k < 2; ++k) {
                out[i][j] += a[i][k] * b[k][j];
            }
        }
    }
}

int main() {
    double data[5] = {2.0, 4.0, 4.0, 4.0, 5.0};
    double a[2][2] = {{1.0, 2.0}, {3.0, 4.0}};
    double b[2][2] = {{0.0, 1.0}, {1.0, 0.0}};
    double c[2][2];
    multiply(a, b, c);
    int count = 0;
    while (count < 5) {
        if (data[count] > 4.0) {
            std::cout << "high at " << count << std::endl;
        } else {
            std::cout << "ok at " << count << std::endl;
        }
        count++;
    }
    std::cout << mean(data, 5) << " " << std::sqrt(variance(data, 5)) << " " << c[0][0] << std::endl;
    return 0;
}
