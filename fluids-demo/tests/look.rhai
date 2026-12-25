// Pictures of the farmyard: still, with the gate up and the crates on fire,
// and into the house.
const TIMEOUT = 300;
const WINDOW = [960, 540];

fn test_yard() {
    wait(2.0);
    screenshot("yard");
}

fn test_fire_and_water() {
    press("g");
    press("f");
    wait(0.1);
    release("g");
    release("f");
    wait(7.0);
    screenshot("fire");
    press("space");
    wait(1.5);
    screenshot("hose");
}

fn test_house() {
    press("c");
    press("h");
    press("n");
    wait(0.1);
    release("c");
    release("h");
    release("n");
    wait(6.0);
    screenshot("house");
}
