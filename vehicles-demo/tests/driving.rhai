const TIMEOUT = 240;
// No pictures here: after the first one every frame is drawn, which takes
// long. They are in look.rhai.
const WINDOW = [160, 90];

fn setup() {
    wait_until(|| mover_grounded(entity("Player")), 3);
}

// Next to the driver's door, whatever the vehicle.
fn get_in(name) {
    let car = entity(name);
    check(vehicle_enter(entity("Player"), car), "the seat is free");
    wait_until(|| vehicle_of(entity("Player")) == car, 1);
    car
}

fn test_walks_to_the_car_and_drives_off() {
    let car = entity("Red car");
    press("w");
    wait_until(|| vehicle_near(entity("Player"), 1.5) == car, 4);
    release("w");
    tap("e");
    wait_until(|| vehicle_of(entity("Player")) == car, 1);
    press("w");
    wait(2.5);
    check(vehicle_speed(car) > 8.0, "it gets going");
    release("w");
    press("s");
    wait_until(|| vehicle_speed(car) < 0.5, 6);
    release("s");
    tap("e");
    wait_until(|| vehicle_of(entity("Player")) == 0, 1);
    wait_until(|| mover_grounded(entity("Player")), 3);
}

fn drives_and_stops(name, turning) {
    let car = get_in(name);
    press("w");
    wait(3);
    note(name + ": " + vehicle_speed(car) + " m/s after 3 s");
    check(vehicle_speed(car) > 4.0, name + " gets going");
    if turning { press("a"); wait(1); release("a"); }
    release("w");
    press("space");
    wait_until(|| abs(vehicle_speed(car)) < 0.5, 12);
    release("space");
    check_eq(vehicle_wheels_on_ground(car), 4);
}

fn test_the_kart_drives() { drives_and_stops("Kart", false); }

fn test_the_buggy_drives() { drives_and_stops("Buggy", false); }

fn test_the_truck_drives_with_its_trailer() { drives_and_stops("Truck", true); }
