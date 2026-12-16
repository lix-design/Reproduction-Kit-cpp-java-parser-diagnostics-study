#include <iostream>
#include <string>
#include <vector>

class Item {
public:
    Item(const std::string& name, int qty, double price)
        : name_(name), qty_(qty), price_(price) {}
    const std::string& name() const { return name_; }
    int qty() const { return qty_; }
    double price() const { return price_; }
    void restock(int amount) {
        if (amount > 0) {
            qty_ += amount;
        }
    }
private:
    std::string name_;
    int qty_;
    double price_;
};

class Inventory {
public:
    void add(const Item& item) {
        items_.push_back(item);
    }
    double totalValue() const {
        double sum = 0.0;
        for (std::size_t i = 0; i < items_.size(); ++i) {
            sum += items_[i].qty() * items_[i].price();
        }
        return sum;
    }
    int find(const std::string& name) const {
        for (std::size_t i = 0; i < items_.size(); ++i) {
            if (items_[i].name() == name) {
                return static_cast<int>(i);
            }
        }
        return -1;
    }
    Item& at(int index) {
        return items_[index];
    }
private:
    std::vector<Item> items_;
};

int main() {
    Inventory inv;
    inv.add(Item("pen", 10, 1.5));
    inv.add(Item("book", 3, 12.0));
    int idx = inv.find("book");
    if (idx >= 0) {
        inv.at(idx).restock(2);
    }
    std::cout << inv.totalValue() << std::endl;
    return 0;
}
