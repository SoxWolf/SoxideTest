// The flock gets to the other meadow over several lanes, not through a shut
// gate; and pictures of the alp.
const TIMEOUT = 900;
const WINDOW = [960, 540];
const FLOCK = 300;

fn setup() {
    wait_until(|| nav_ready(), 30);
    wait(0.5);
}

// Seconds until `share` of them have come to the east meadow.
fn cross(share) {
    let t = 0.0;
    while t < 240.0 {
        wait(1.0);
        t += 1.0;
        let there = 0;
        for i in 1..FLOCK + 1 { if get_translation(entity(`sheep ${i}`))[0] > 36.0 { there += 1; } }
        if there >= share * FLOCK { return t; }
    }
    t
}

fn test_it_spreads_over_the_lanes() {
    tap("1");
    let took = cross!(0.97);
    let passed = global_get("crowd_demo", "passed");
    note(`${took} s, gates ${passed}`);
    check(took < 130.0, "they take too long");
    check(passed[1] > 20 && passed[2] > 20, `they all take the main gate: ${passed}`);
}

fn test_without_avoiding_they_queue() {
    tap("v");
    tap("1");
    let took = cross!(0.97);
    let passed = global_get("crowd_demo", "passed");
    note(`${took} s, gates ${passed}`);
}

fn test_a_shut_gate_sends_them_elsewhere() {
    tap("1");
    wait(4.0);
    tap("g");
    wait(3.0);
    let before = global_get("crowd_demo", "passed")[0];
    let took = cross!(0.95);
    let passed = global_get("crowd_demo", "passed");
    note(`${took} s, gates ${passed}, ${before} before it was shut`);
    check(passed[0] - before < 3, `they walk through the shut gate: ${passed}`);
}

// One picture each: after the first one every frame is drawn.
fn test_picture_of_the_alp() {
    tap("1");
    wait(16.0);
    screenshot("the alp");
}

fn test_picture_of_the_main_gate() {
    tap("c");
    tap("1");
    wait(14.0);
    screenshot("the main gate");
}

fn test_picture_of_a_sheep() {
    tap("c"); tap("c");
    wait(4.0);
    screenshot("a sheep");
}

fn test_picture_of_the_square() {
    tap("c"); tap("c"); tap("c");
    tap("2");
    wait(36.0);
    screenshot("the square");
}

fn test_picture_from_above() {
    tap("c"); tap("c"); tap("c"); tap("c");
    tap("1");
    wait(18.0);
    screenshot("from above");
}
