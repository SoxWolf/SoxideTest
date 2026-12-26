// Pictures of the square. Slow without a graphics card.
const TIMEOUT = 5400;
const WINDOW = [1280, 720];

fn setup() { wait(0.5); }

fn test_picture_of_the_walk() { wait(1.2); screenshot("on their way"); }

fn test_picture_of_the_errands() { wait(6.0); screenshot("the lantern and the apples"); }

fn test_picture_of_the_bench() {
    tap("1");
    hold("z", 0.6);
    wait(6.5);
    screenshot("the bench");
}
