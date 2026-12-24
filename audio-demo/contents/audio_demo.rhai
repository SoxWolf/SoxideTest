// WASD walk (Shift runs), arrows or the right mouse button look. O opens the
// door between the hall and the room, Space fires, M speaks over the
// loudspeakers, 1-4 set how dangerous it gets, K finds a treasure, X puts the
// head under water, B rings many bells at once, H is for headphones.

// Functions see what they are given only, so the state travels as `this`.
let demo = #{
    started: false,
    eye: [-6.0, 1.7, 8.0],
    yaw: 0.0,
    pitch: 0.0,
    mouse: [0.0, 0.0],
    walked: 0.0,
    ground: "grass",
    door_open: false,
    danger: 0,
    under_water: false,
    headphones: false,
};

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    let lines = [
        "WASD: walk   arrows / right mouse: look   O: door   Space: shoot   R: start over",
        "1 2 3 4: danger   K: treasure   M: loudspeakers   X: head under water   B: many bells   H: headphones",
    ];
    for i in 0..lines.len() {
        ui_add_label(lines[i], 26.0, "bottom", 0.0, -76.0 + i * 40.0, 1800.0, 40.0);
    }
    ui_add_label("", 26.0, "top", 0.0, 36.0, 1800.0, 40.0);
    ui_name_last("now");
}

fn update(dt) {
    if key_just_pressed("r") {
        music_stop(0.2);
        load_scene("scenes/house.soxscene");
        demo.started = false;
        return;
    }
    if find_by_name("camera") == 0 { return; }
    if !demo.started { demo.enter(); }
    demo.walk(dt);
    demo.door(dt);
    demo.sounds();
    demo.show();
}

fn enter() {
    this.started = true;
    this.eye = [-6.0, 1.7, 8.0];
    this.yaw = 0.0;
    this.pitch = 0.0;
    this.door_open = false;
    this.danger = 0;
    this.under_water = false;
    audio_state("mood", "calm");
    audio_state("head", "in the air");
    audio_param("danger", 0.0);
    sound_start("ambience/wind.soxsound");
    music_play("music/score.soxmusic");
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}

fn walk(dt) {
    this.yaw += axis("right", "left") * 95.0 * dt;
    this.pitch += axis("down", "up") * 60.0 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        this.yaw -= (now[0] - this.mouse[0]) * 0.2;
        this.pitch -= (now[1] - this.mouse[1]) * 0.2;
    }
    this.mouse = now;
    this.pitch = this.pitch.max(-80.0).min(80.0);

    let turn = this.yaw.to_radians();
    let f = axis("s", "w");
    let s = axis("a", "d");
    let speed = if key_pressed("shift") { 5.0 } else { 2.6 };
    let dx = -sin(turn) * f + cos(turn) * s;
    let dz = -cos(turn) * f - sin(turn) * s;
    let long = sqrt(dx * dx + dz * dz);
    let moved = 0.0;
    if long > 0.0 {
        // One axis at a time, to slide along the walls.
        for way in [[dx / long, 0.0], [0.0, dz / long]] {
            let step = sqrt(way[0] * way[0] + way[1] * way[1]) * speed * dt;
            if step > 0.0 && free(this.eye, way) {
                let size = sqrt(way[0] * way[0] + way[1] * way[1]);
                this.eye[0] += way[0] / size * step;
                this.eye[2] += way[1] / size * step;
                moved += step;
            }
        }
    }
    this.ground = ground_at(this.eye[0], this.eye[2]);
    audio_switch("ground", this.ground);
    audio_param("indoors", if audio_room() == 0 { 0.0 } else { 1.0 });
    this.walked += moved;
    if this.walked > speed * 0.32 + 0.6 {
        this.walked = 0.0;
        sound_start("sfx/step.soxsound");
    }

    let tilt = this.pitch.to_radians();
    let eye = this.eye;
    let camera = find_by_name("camera");
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, eye[0] - sin(turn) * cos(tilt), eye[1] + sin(tilt), eye[2] - cos(turn) * cos(tilt));
}

// Whether nothing stands in the way, at the knees and at the chest.
fn free(eye, way) {
    let long = sqrt(way[0] * way[0] + way[1] * way[1]);
    for height in [-1.1, -0.3] {
        if raycast(eye[0], eye[1] + height, eye[2], way[0] / long, 0.0, way[1] / long, 0.4) != () {
            return false;
        }
    }
    true
}

fn ground_at(x, z) {
    if z > -14.0 && z < -2.0 && x > -12.0 && x < 0.3 { return "stone"; }
    if z > -8.0 && z < -2.0 && x >= 0.3 && x < 6.3 { return "wood"; }
    "grass"
}

fn door(dt) {
    let door = find_by_name("door");
    if key_just_pressed("o") {
        this.door_open = !this.door_open;
        sound_start_on("sfx/door.soxsound", door);
    }
    let at = get_translation(door);
    let to = if this.door_open { -6.7 } else { -5.0 };
    let step = 1.9 * dt;
    let z = at[2] + (to - at[2]).max(-step).min(step);
    set_translation(door, at[0], at[1], z);
    // The opening the sound goes through follows the door.
    audio_portal_open(find_by_name("doorway"), ((-5.0 - z) / 1.2).max(0.0).min(1.0));
}

fn sounds() {
    let eye = this.eye;
    let turn = this.yaw.to_radians();
    if key_just_pressed("space") {
        sound_start_at("sfx/shot.soxsound", eye[0] - sin(turn), eye[1], eye[2] - cos(turn));
    }
    if key_just_pressed("m") { sound_start("sfx/announcer.soxsound"); }
    if key_just_pressed("k") { music_stinger("treasure"); }
    for i in 0..4 {
        if key_just_pressed("" + (i + 1)) {
            this.danger = i;
            audio_state("mood", if i == 0 { "calm" } else { "fight" });
            audio_param("danger", i * 33.0 + 1.0);
        }
    }
    if key_just_pressed("x") {
        this.under_water = !this.under_water;
        audio_state("head", if this.under_water { "under water" } else { "in the air" });
    }
    if key_just_pressed("h") {
        this.headphones = !this.headphones;
        audio_headphones(this.headphones);
    }
    if key_just_pressed("b") {
        for i in 0..150 {
            let angle = i * 2.4;
            let far = 2.0 + i * 0.3;
            sound_start_at("sfx/bell.soxsound", eye[0] + far * cos(angle), 2.0, eye[2] + far * sin(angle));
        }
    }
}

fn show() {
    let room = audio_room();
    let place = if room == 0 { "outside" }
        else if room == find_by_name("hall air") { "in the hall" }
        else { "in the room" };
    let water = if this.under_water { "   under water" } else { "" };
    let ears = if this.headphones { "   headphones" } else { "" };
    let bar = (music_beat() / 4.0).to_int() + 1;
    ui_set_text("now", place + "   ground: " + this.ground + "   music: " + music_segment()
        + ", bar " + bar + "   danger " + (this.danger + 1) + water + ears);
}
