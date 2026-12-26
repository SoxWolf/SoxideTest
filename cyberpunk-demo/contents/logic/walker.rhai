// The heroine: how her body moves, and getting into a car.

let clip = "idle";

fn start() { add_input_context("drive", 0); }

fn update(dt) {
    let body = find_by_name("Player body");
    let going = mover_velocity(me());
    let speed = if going.is_empty() { 0.0 } else { hypot(going[0], going[2]) };
    let now = if vehicle_of(me()) != 0 { "sit" } else if speed > 2.4 { "jog" } else if speed > 0.3 { "walk" } else { "idle" };
    if now != clip { clip = now; anim_play(body, clip); }
    let car = vehicle_near(me(), 2.8);
    if car != 0 && vehicle_of(me()) == 0 && controller_of(me()) != 0 {
        let size = hud_screen();
        hud_text(size[0] * 0.5 - 60.0, size[1] * 0.66, 28.0, "E   get in");
    }
}
