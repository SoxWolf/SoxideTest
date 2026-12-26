// Pictures of the camp.
const TIMEOUT = 300;
const WINDOW = [960, 540];

fn test_camp() {
    wait(4.0);
    screenshot("camp");
}

fn test_explosion() {
    wait(2.0);
    tap("space");
    wait(0.35);
    screenshot("explosion", #{ settle: 1 });
}
