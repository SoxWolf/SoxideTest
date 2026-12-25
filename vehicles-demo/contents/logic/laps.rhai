// Drives the vehicle it is on from one "way" to the next, over and over.

// In m/s. It slows down for bends by itself.
export let speed = 17.0;

let next = 1;
let stuck = 0.0;

fn update(dt) {
    let goal = find_by_name("way " + next);
    if goal == 0 {
        next = 0;
        return;
    }
    let at = get_translation(goal);
    let left = vehicle_drive_to(me(), at[0], at[1], at[2], speed);
    if left < 9.0 { next += 1; }

    // Pushed off the road, or blocked: back on it at the last point.
    stuck = if abs(vehicle_speed(me())) < 0.5 { stuck + dt } else { 0.0 };
    if stuck > 4.0 {
        stuck = 0.0;
        let last = get_translation(find_by_name("way " + (next - 1).max(0)));
        vehicle_place(me(), last[0], last[1] + 0.7, last[2], atan(last[0] - at[0], last[2] - at[2]).to_degrees());
    }
}
