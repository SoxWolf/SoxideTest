// Pictures of every view. Without a graphics card with ray tracing each takes
// minutes.
const TIMEOUT = 1800;
const WINDOW = [1280, 720];

fn look(key, name) {
    // The first seconds are for the crowd to spread out.
    wait(6.0);
    tap("h");
    tap(key);
    // The camera behind the heroine takes a moment to get there.
    if key == "0" { wait(1.5); }
    // Traced light needs some pictures to settle.
    measure(name, 0.05);
    screenshot(name, #{ settle: 10, tolerance: 0.15, max_different: 0.08 });
}

fn test_avenue() { look!("1", "avenue"); }
fn test_plaza() { look!("2", "plaza"); }
fn test_alley() { look!("3", "alley"); }
fn test_street_level() { look!("4", "street level"); }
fn test_from_above() { look!("5", "from above"); }
fn test_flying_cars() { look!("6", "flying cars"); }
fn test_basin() { look!("7", "basin"); }
fn test_shops() { look!("8", "shops"); }
fn test_walking() { look!("0", "walking"); }

fn test_a_blast() {
    wait(6.0);
    tap("h");
    tap("0");
    wait(0.2);
    unpossess(find_by_name("controls"));
    let eye = find_by_name("camera");
    set_translation(eye, 4.0, 1.5, 6.6);
    look_at(eye, 11.9, 1.0, 4.2);
    measure("before", 0.05);
    tap("g");
    measure("blast", 0.25);
    screenshot("a blast", #{ settle: 6, tolerance: 0.2, max_different: 0.2 });
}
