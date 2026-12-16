import java.util.ArrayList;

public class P1 {
    static class Item {
        private final String name;
        private int qty;
        private final double price;

        Item(String name, int qty, double price) {
            this.name = name;
            this.qty = qty;
            this.price = price;
        }
        String name() { return name; }
        int qty() { return qty; }
        double price() { return price; }
        void restock(int amount) {
            if (amount > 0) {
                qty += amount;
            }
        }
    }

    static class Inventory {
        private final ArrayList<Item> items = new ArrayList<Item>();

        void add(Item item) {
            items.add(item);
        }
        double totalValue() {
            double sum = 0.0;
            for (int i = 0; i < items.size(); ++i) {
                sum += items.get(i).qty() * items.get(i).price();
            }
            return sum;
        }
        int find(String name) {
            for (int i = 0; i < items.size(); ++i) {
                if (items.get(i).name().equals(name)) {
                    return i;
                }
            }
            return -1;
        }
        Item at(int index) {
            return items.get(index);
        }
    }

    public static void main(String[] args) {
        Inventory inv = new Inventory();
        inv.add(new Item("pen", 10, 1.5));
        inv.add(new Item("book", 3, 12.0));
        int idx = inv.find("book");
        if (idx >= 0) {
            inv.at(idx).restock(2);
        }
        System.out.println(inv.totalValue());
    }
}
