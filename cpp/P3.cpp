#include <iostream>
#include <stdexcept>

template <typename T>
class Stack {
public:
    explicit Stack(int capacity) : data_(new T[capacity]), size_(0), capacity_(capacity) {}
    ~Stack() { delete[] data_; }
    void push(const T& value) {
        if (size_ == capacity_) {
            throw std::runtime_error("overflow");
        }
        data_[size_++] = value;
    }
    T pop() {
        if (size_ == 0) {
            throw std::runtime_error("underflow");
        }
        return data_[--size_];
    }
    bool empty() const { return size_ == 0; }
private:
    T* data_;
    int size_;
    int capacity_;
};

int main() {
    Stack<int> s(4);
    for (int i = 1; i <= 3; ++i) {
        s.push(i * i);
    }
    int total = 0;
    while (!s.empty()) {
        total += s.pop();
    }
    try {
        s.pop();
    } catch (const std::exception& e) {
        std::cout << e.what() << std::endl;
    }
    std::cout << total << std::endl;
    return 0;
}
