// Pictures of every stand, with and without the new materials.
const TIMEOUT = 300;
const WINDOW = [960, 540];

fn pictures(kind) {
    for i in 1..4 {
        tap(`${i}`);
        wait(0.3);
        screenshot(`${kind}-${i}`);
    }
}

fn test_every_stand() {
    wait(0.5);
    tap("space");
    tap("p");
    pictures("new");
    tap("m");
    pictures("plain");
}
