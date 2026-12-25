// The herd goes its way, walking and galloping, as a crowd or one by one; and
// pictures of it.
const TIMEOUT = 900;
const WINDOW = [960, 540];

fn setup() { wait(0.5); }

fn herd() { global_get("migration", "herd") }

// Metres that every tenth of them goes on in a second: the middle one of all.
fn pace() {
    let before = [];
    let some = [];
    let all = herd!();
    let i = 0;
    while i < all.len() { some.push(all[i]); before.push(get_translation(all[i])[0]); i += 10; }
    wait(1.0);
    let went = [];
    for k in 0..some.len() { went.push(get_translation(some[k])[0] - before[k]); }
    went.sort();
    went[went.len() / 2]
}

fn test_they_walk_and_gallop() {
    let all = herd!();
    note(`${all.len()} animals`);
    check(all.len() > 3000, "a small herd");
    let walk = pace!();
    tap("2");
    wait(1.0);
    let gallop = pace!();
    note(`walk ${walk} m/s, gallop ${gallop} m/s`);
    check(walk > 1.0 && walk < 1.6, "they do not walk");
    check(gallop > 6.0 && gallop < 9.0, "they do not gallop");
}

// The same steps for the same way, whoever looks.
fn test_a_crowd_goes_as_far_as_one_by_one() {
    let a = pace!();
    tap("k");
    wait(0.2);
    let b = pace!();
    note(`as a crowd ${a} m/s, one by one ${b} m/s`);
    check(abs(a - b) < 0.05, "they go at another pace");
}

fn test_picture_of_the_ford() {
    tap("2");
    wait(9.0);
    screenshot("the ford");
}

fn test_picture_of_the_water() {
    tap("c");
    tap("2");
    wait(7.0);
    screenshot("the water");
}

fn test_picture_of_one_of_them() {
    tap("c"); tap("c");
    wait(4.0);
    screenshot("one of them");
}

fn test_picture_from_above() {
    tap("c"); tap("c"); tap("c");
    wait(3.0);
    screenshot("from above");
}
