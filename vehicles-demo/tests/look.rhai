// Pictures of the place and of what drives in it.
const TIMEOUT = 300;
const WINDOW = [960, 540];

// A camera of its own, that looks from one place at another.
fn look(eye, target) {
    despawn(entity("camera"));
    spawn_camera(eye[0], eye[1], eye[2], target[0], target[1], target[2]);
    wait(1.0);
}

fn test_paddock() {
    look([-14.5, 1.9, 9.5], [2.0, 0.6, 0.0]);
    screenshot("paddock");
}

fn test_start() {
    look([1.5, 2.2, 28.5], [22.0, 1.6, 16.0]);
    screenshot("start");
}

fn test_workshop() {
    look([29.0, 1.9, -5.0], [41.0, 1.3, -11.5]);
    screenshot("workshop");
}

fn test_bend() {
    look([84.0, 7.0, 30.0], [96.0, 0.0, -14.0]);
    screenshot("bend");
}

// Behind a vehicle after three seconds, as the player sees it.
fn drive(name) {
    wait_until(|| mover_grounded(entity("Player")), 3);
    vehicle_enter(entity("Player"), entity(name));
    press("w");
    wait(3.0);
    screenshot(name.to_lower().split(" ")[0]);
}

fn test_on_foot() {
    wait_until(|| mover_grounded(entity("Player")), 3);
    press("w");
    wait_until(|| vehicle_near(entity("Player"), 1.5) == entity("Red car"), 4);
    screenshot("on_foot");
}

fn test_red_car() { drive("Red car"); }

fn test_kart() { drive("Kart"); }

fn test_buggy() { drive("Buggy"); }

fn test_truck() { drive("Truck"); }
