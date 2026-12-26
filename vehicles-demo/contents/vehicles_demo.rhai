// WASD walk and drive, Space jumps or pulls the handbrake, E gets in and out.
// R puts the vehicle back on its wheels, T starts over. Arrows or the right
// mouse button turn the camera.

let looking = false;
// Highest it has turned so far, for the bar.
let top_rpm = 6500.0;

fn start() {
    add_input_context("drive", 0);
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("WASD walk, drive   Space jump, handbrake   E get in and out   R back on its wheels   T again   Arrows / right button: look",
                 24.0, "bottom", 0.0, -36.0, 1700.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("t") {
        load_scene("scenes/track.soxscene");
        return;
    }
    let held = mouse_pressed("right");
    if held != looking {
        looking = held;
        if held { add_input_context("look", 1); } else { remove_input_context("look"); }
        lock_mouse(held);
    }

    let me = find_by_name("Player");
    let car = vehicle_of(me);
    move_body(me, car);
    if car == 0 {
        top_rpm = 6500.0;
        let near = vehicle_near(me, 2.5);
        if near != 0 {
            let size = hud_screen();
            hud_text(size[0] * 0.5 - 90.0, size[1] * 0.62, 30.0, "E   " + name_of(near));
        }
        return;
    }
    if key_just_pressed("r") { vehicle_upright(car); }
    top_rpm = top_rpm.max(vehicle_rpm(car));
    dashboard(car, vehicle_rpm(car) / top_rpm);
}

// The body of the player runs, stands or sits at the wheel.
fn move_body(me, car) {
    let going = mover_velocity(me);
    let clip = if car != 0 { "sit" } else if going[0] ** 2.0 + going[2] ** 2.0 > 1.0 { "jog" } else { "idle" };
    let body = find_by_name("Player body");
    if anim_clip(body) != clip { anim_play(body, clip); }
}

fn name_of(vehicle) {
    for name in ["Red car", "White car", "Kart", "Buggy", "Truck"] {
        if find_by_name(name) == vehicle { return name; }
    }
    "Vehicle"
}

fn dashboard(car, turning) {
    let size = hud_screen();
    // Drawn for a screen 720 high, and as large as that on any other.
    let k = size[1] / 720.0;
    let x = size[0] - 330.0 * k;
    let y = size[1] - 190.0 * k;
    hud_rect(x, y, 300.0 * k, 120.0 * k, 0.02, 0.02, 0.03, 0.6);
    let speed = abs(vehicle_speed(car)) * 3.6;
    hud_text(x + 20.0 * k, y + 14.0 * k, 56.0 * k, "" + speed.round().to_int());
    hud_text(x + 135.0 * k, y + 42.0 * k, 24.0 * k, "km/h");
    let gear = vehicle_gear(car);
    hud_text(x + 240.0 * k, y + 14.0 * k, 56.0 * k, if gear < 0 { "R" } else if gear == 0 { "N" } else { "" + gear });
    hud_rect(x + 20.0 * k, y + 88.0 * k, 260.0 * k, 12.0 * k, 0.2, 0.2, 0.22, 0.9);
    hud_rect(x + 20.0 * k, y + 88.0 * k, 260.0 * turning * k, 12.0 * k, 0.9, 0.9 - 0.7 * turning, 0.15, 1.0);
}
