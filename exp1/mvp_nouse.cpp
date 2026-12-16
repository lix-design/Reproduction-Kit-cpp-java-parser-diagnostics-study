#include <iostream>
struct Timer { };
struct TimeKeeper {
    explicit TimeKeeper(Timer) { }
    void start() { std::cout << "started\n"; }
};
int main() {
    TimeKeeper time_keeper(Timer());
    return 0;
}
