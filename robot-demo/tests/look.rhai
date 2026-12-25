// Pictures of the yard. Slow without a graphics card.
const TIMEOUT = 1500;
const WINDOW = [1280, 720];

fn setup() { wait(1.5); }

fn test_picture_of_the_robot() {
    wait(1.0);
    measure("frames", 0.1);
    screenshot("the robot");
}

fn test_picture_of_the_slats() { wait(6.5); screenshot("over the slats"); }

fn test_picture_of_a_dozen() {
    tap("m");
    hold("x", 0.6);
    hold("left", 2.0);
    wait(5.0);
    hold("left", 0.7);
    screenshot("a dozen");
}

fn test_picture_of_the_cow() {
    tap("2");
    wait(3.0);
    screenshot("the cow");
}
