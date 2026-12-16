public class P3 {
    static class Stack<T> {
        private final Object[] data;
        private int size;
        private final int capacity;

        Stack(int capacity) {
            this.data = new Object[capacity];
            this.size = 0;
            this.capacity = capacity;
        }
        void push(T value) {
            if (size == capacity) {
                throw new RuntimeException("overflow");
            }
            data[size++] = value;
        }
        @SuppressWarnings("unchecked")
        T pop() {
            if (size == 0) {
                throw new RuntimeException("underflow");
            }
            return (T) data[--size];
        }
        boolean isEmpty() { return size == 0; }
    }

    public static void main(String[] args) {
        Stack<Integer> s = new Stack<Integer>(4);
        for (int i = 1; i <= 3; ++i) {
            s.push(i * i);
        }
        int total = 0;
        while (!s.isEmpty()) {
            total += s.pop();
        }
        try {
            s.pop();
        } catch (RuntimeException e) {
            System.out.println(e.getMessage());
        }
        System.out.println(total);
    }
}
