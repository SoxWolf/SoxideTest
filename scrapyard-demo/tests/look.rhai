// Pictures of the scrapyard.
const TIMEOUT = 1500;
const WINDOW = [960, 540];

fn test_picture_of_the_yard() { wait(9.0); screenshot("the yard"); }

fn test_picture_of_the_belts() { wait(6.0); tap("2"); screenshot("the belts"); }

fn test_picture_of_the_crane() { wait(13.0); tap("3"); screenshot("the crane"); }

fn test_picture_of_the_separator() { wait(5.0); tap("4"); screenshot("the separator"); }

fn test_picture_of_toys_and_tarps() {
    wait(2.0);
    tap("5");
    wait(0.1);
    tap("c");
    wait(0.6);
    screenshot("toys and tarps");
}

fn test_picture_of_dents() {
    wait(1.0);
    tap("6");
    for way in ["d", "a", "a", "d"] {
        click(480, 270);
        wait(0.3);
        hold(way, 0.12);
    }
    wait(1.0);
    tap("6");
    hold("w", 0.3);
    screenshot("dents");
}
