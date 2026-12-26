// 1-9 pick the weather, 0 lets the forecast of the scene run again. WASD fly
// (Shift faster), Q / E down and up, arrows or the right mouse button look.
// Z / C move the sun, F lights both fires, P hides the panel, R starts over.

const KINDS = ["Clear", "Cloudy", "Overcast", "Drizzle", "Rain", "Storm", "Snow", "Blizzard", "Fog"];
const CHANGE_SECONDS = 6.0;

// Functions see what they are given only, so the state travels as `this`.
let demo = #{
    eye: [],
    yaw: 0.0,
    pitch: 0.0,
    mouse: [0.0, 0.0],
    chosen: "forecast",
    panel: true,
    frames: 0,
    elapsed: 0.0,
    fps: 0,
};

fn update(dt) {
    if key_just_pressed("r") {
        load_scene("scenes/square.soxscene");
        demo.eye = [];
        demo.chosen = "forecast";
        return;
    }
    if find_by_name("camera") == 0 { return; }
    if demo.eye.is_empty() || scene_changed() { demo.enter(); }
    demo.pick_weather(KINDS, CHANGE_SECONDS);
    demo.fly(dt);
    let sun = axis("z", "c");
    if sun != 0.0 { set_time_of_day((get_time_of_day() + sun * 2.0 * dt + 24.0) % 24.0); }
    if key_just_pressed("f") {
        for name in ["fire in the open", "fire under the roof"] { ignite(find_by_name(name)); }
    }
    let eye = demo.eye;
    audio_param("sheltered", if is_sheltered(eye[0], eye[1], eye[2]) { 1.0 } else { 0.0 });
    demo.show(KINDS, dt);
}

// The camera starts where the scene has it.
fn enter() {
    let camera = find_by_name("camera");
    let ahead = get_forward(camera);
    this.eye = get_translation(camera);
    this.yaw = atan(-ahead[0], -ahead[2]).to_degrees();
    this.pitch = asin(ahead[1]).to_degrees();
}

fn pick_weather(kinds, seconds) {
    for i in 0..kinds.len() {
        if key_just_pressed("" + (i + 1)) {
            set_weather(kinds[i], seconds);
            this.chosen = kinds[i];
        }
    }
    if key_just_pressed("0") {
        follow_forecast(true);
        this.chosen = "forecast";
    }
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}

fn fly(dt) {
    let turn_speed = 95.0;
    let drag = 0.2;
    this.yaw += axis("right", "left") * turn_speed * dt;
    this.pitch += axis("down", "up") * turn_speed * 0.6 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        this.yaw -= (now[0] - this.mouse[0]) * drag;
        this.pitch -= (now[1] - this.mouse[1]) * drag;
    }
    this.mouse = now;
    this.pitch = this.pitch.max(-85.0).min(85.0);

    let turn = this.yaw.to_radians();
    let tilt = this.pitch.to_radians();
    let aim = [-sin(turn) * cos(tilt), sin(tilt), -cos(turn) * cos(tilt)];
    let right = [cos(turn), 0.0, -sin(turn)];
    let f = axis("s", "w");
    let s = axis("a", "d");
    let step = dt * if key_pressed("shift") { 12.0 } else { 4.0 };
    let x = this.eye[0] + (aim[0] * f + right[0] * s) * step;
    let y = (this.eye[1] + (aim[1] * f + axis("q", "e")) * step).max(0.3);
    let z = this.eye[2] + (aim[2] * f + right[2] * s) * step;
    this.eye = [x, y, z];
    let camera = find_by_name("camera");
    set_translation(camera, x, y, z);
    look_at(camera, x + aim[0], y + aim[1], z + aim[2]);
}

fn percent(v) {
    "" + (v * 100.0).round().to_int() + "%"
}

fn show(kinds, dt) {
    this.frames += 1;
    this.elapsed += dt;
    if this.elapsed >= 0.5 {
        this.fps = (this.frames / this.elapsed).round().to_int();
        this.frames = 0;
        this.elapsed = 0.0;
    }
    if key_just_pressed("p") { this.panel = !this.panel; }
    if !this.panel { return; }
    let w = get_weather();
    if w == () { return; }
    hud_rect(20.0, 20.0, 430.0, 300.0, 0.0, 0.0, 0.0, 0.55);
    hud_text(36.0, 32.0, 24.0, "Weather: " + this.chosen + "   " + this.fps + " fps");
    let lines = [
        "rain " + percent(w.rain) + "   snow " + percent(w.snow) + "   clouds " + percent(w.clouds),
        "wind " + w.wind.round().to_int() + " m/s   ground wet " + percent(w.wetness) + "   white " + percent(w.snow_cover),
        "",
        "1 Clear   2 Cloudy   3 Overcast",
        "4 Drizzle   5 Rain   6 Storm",
        "7 Snow   8 Blizzard   9 Fog   0 forecast",
        "Z C  sun     F  light the fires",
        "WASD  fly     P  hide     R  start over",
    ];
    let y = 70.0;
    for line in lines {
        hud_text(36.0, y, 20.0, line);
        y += 29.0;
    }
}
