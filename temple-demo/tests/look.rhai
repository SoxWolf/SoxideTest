// Fewer triangles for the same picture, and pictures of the temple.
const TIMEOUT = 900;
const WINDOW = [960, 540];

fn setup() { wait(1.0); }

fn visit(view) {
    tap(view);
    wait(3.5);
    drawn!();
}

// Nothing is drawn in a test until it asks for it.
fn drawn() {
    measure("frames", 0.1);
    wait(0.3);
    drawn_triangles()
}

fn test_a_fraction_of_the_triangles() {
    let chosen = drawn!();
    note(`${chosen} triangles of 50 million`);
    check(chosen > 100000, "hardly anything is drawn");
    check(chosen < 2000000, "too many are drawn");
}

fn test_the_keys_switch() {
    tap("v");
    check(!get_graphics("virtual_geometry"), "V does nothing");
    tap("v");
    check(get_graphics("virtual_geometry"), "V does not switch it on again");
    tap("t");
    check(get_graphics("show_triangles"), "T does nothing");
}

fn test_picture_of_the_temple() { drawn!(); screenshot("the temple"); }
fn test_picture_of_the_guards() { visit!("2"); screenshot("the guards"); }
fn test_picture_of_a_bull() { visit!("3"); screenshot("a winged bull"); }
fn test_picture_of_the_columns() { visit!("4"); screenshot("the columns"); }
fn test_picture_from_above() { visit!("5"); screenshot("from above"); }

fn test_picture_of_the_triangles() {
    tap("t");
    drawn!();
    screenshot("the triangles");
}
