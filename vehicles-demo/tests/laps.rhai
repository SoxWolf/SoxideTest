const TIMEOUT = 240;
// Nothing here is about the picture.
const WINDOW = [160, 90];

fn test_the_white_car_goes_around() {
    let car = entity("White car");
    let start = get_translation(car);
    let far = 0.0;
    let slowest = 100.0;
    wait(3);
    for i in 0..45 {
        wait(1);
        let at = get_translation(car);
        far = far.max(sqrt((at[0] - start[0]) ** 2.0 + (at[2] - start[2]) ** 2.0));
        slowest = slowest.min(vehicle_speed(car));
    }
    note("up to " + far + " m away, never slower than " + slowest + " m/s");
    check(far > 100.0 && slowest > 3.0, "it keeps going around");
}
