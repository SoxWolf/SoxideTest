// Pictures of the hall from the meadow, from its door, and of the room through
// its window.
const TIMEOUT = 300;
const WINDOW = [960, 540];

fn hold(keys, seconds) {
    for key in keys { press(key); }
    wait(seconds);
    for key in keys { release(key); }
}

fn test_outside() {
    wait(2.0);
    screenshot("outside");
}

fn test_hall() {
    wait(0.5);
    hold(["w", "shift"], 2.1);
    wait(1.5);
    screenshot("hall");
}

fn test_room() {
    wait(0.5);
    hold(["d", "shift"], 1.82);
    hold(["w", "shift"], 2.2);
    wait(1.0);
    screenshot("room");
}
