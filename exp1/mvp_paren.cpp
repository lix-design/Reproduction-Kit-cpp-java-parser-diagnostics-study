#include <iostream>
struct Timer { };
struct TimeKeeper {
    explicit TimeKeeper(Timer) { }
    void start() { std::cout << "started\n"; }
};
int main() {
    TimeKeeper time_keeper((Timer()));
    time_keeper.start();
    return 0;
}
