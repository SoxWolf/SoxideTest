// The wall breaks, chips fly and come to rest, and pictures of it.
const TIMEOUT = 900;
const WINDOW = [960, 540];

fn setup() { wait(1.5); }

// Nothing is drawn in a test until it asks for it, and only what is drawn
// has chips.
fn drawn(seconds) { measure("frames", seconds); }

fn fire() {
    press("space");
    wait(0.1);
    release("space");
}

// Without the plants, which take most of the time to draw.
fn bare() {
    for name in ["grass", "tall grass", "flowers", "wood 1", "wood 2", "wood 3"] { despawn(find_by_name(name)); }
}

fn test_a_shot_makes_chips() {
    bare!();
    tap("2");
    drawn!(0.3);
    let before = rubble_count();
    check(before > 5000, "the bin is empty");
    fire!();
    drawn!(0.5);
    let made = rubble_count() - before;
    note(`${made} chips from one shot`);
    check(made > 300, "hardly a chip");
}

fn test_the_switch_takes_them_away() {
    bare!();
    drawn!(0.2);
    tap("n");
    drawn!(0.1);
    check_eq(rubble_count(), 0);
    tap("n");
    press("f");
    drawn!(0.3);
    release("f");
    check(rubble_count() > 100, "no gravel falls");
}

fn test_picture_of_the_castle() { drawn!(0.2); screenshot("the castle"); }

fn test_picture_of_a_hit() {
    tap("2");
    drawn!(0.1);
    fire!();
    drawn!(0.35);
    screenshot("a hit");
}

fn test_picture_of_the_breach() {
    tap("2");
    bare!();
    for i in 0..4 {
        fire!();
        drawn!(0.5);
        wait(0.5);
    }
    drawn!(1.0);
    screenshot("the breach");
}

fn test_picture_of_a_powder_keg() {
    tap("3");
    bare!();
    drawn!(0.8);
    tap("g");
    drawn!(0.6);
    screenshot("a powder keg");
}
