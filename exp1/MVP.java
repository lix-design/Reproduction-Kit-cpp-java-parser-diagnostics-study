class Timer { }
class TimeKeeper {
    TimeKeeper(Timer t) { }
    void start() { System.out.println("started"); }
}
public class MVP {
    public static void main(String[] args) {
        TimeKeeper timeKeeper = new TimeKeeper(new Timer());
        timeKeeper.start();
    }
}
