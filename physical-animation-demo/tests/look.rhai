// Pictures of the three creatures, and of a fall.
const TIMEOUT = 300;
const WINDOW = [960, 540];

fn tap(keys) {
    for key in keys { press(key); }
    wait(0.1);
    for key in keys { release(key); }
}

fn test_person() {
    wait(1.5);
    screenshot("person");
}

fn test_dog() {
    tap(["2"]);
    wait(2.0);
    screenshot("dog");
}

fn test_spider() {
    tap(["3"]);
    wait(2.0);
    screenshot("spider");
}

fn test_fall() {
    wait(1.0);
    tap(["shift", "space"]);
    wait(1.2);
    screenshot("fall");
}
