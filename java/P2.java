public class P2 {
    static double mean(double[] data, int n) {
        double sum = 0.0;
        for (int i = 0; i < n; ++i) {
            sum += data[i];
        }
        return sum / n;
    }

    static double variance(double[] data, int n) {
        double m = mean(data, n);
        double acc = 0.0;
        for (int i = 0; i < n; ++i) {
            double d = data[i] - m;
            acc += d * d;
        }
        return acc / (n - 1);
    }

    static void multiply(double[][] a, double[][] b, double[][] out) {
        for (int i = 0; i < 2; ++i) {
            for (int j = 0; j < 2; ++j) {
                out[i][j] = 0.0;
                for (int k = 0; k < 2; ++k) {
                    out[i][j] += a[i][k] * b[k][j];
                }
            }
        }
    }

    public static void main(String[] args) {
        double[] data = {2.0, 4.0, 4.0, 4.0, 5.0};
        double[][] a = {{1.0, 2.0}, {3.0, 4.0}};
        double[][] b = {{0.0, 1.0}, {1.0, 0.0}};
        double[][] c = new double[2][2];
        multiply(a, b, c);
        int count = 0;
        while (count < 5) {
            if (data[count] > 4.0) {
                System.out.println("high at " + count);
            } else {
                System.out.println("ok at " + count);
            }
            count++;
        }
        System.out.println(mean(data, 5) + " " + Math.sqrt(variance(data, 5)) + " " + c[0][0]);
    }
}
