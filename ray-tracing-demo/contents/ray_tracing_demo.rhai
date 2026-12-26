// 1-3 change scene. G, B, H, R, L switch the ray traced effects one by one,
// T all of them. N shares the rays out by need, V shows them. WASD fly (Shift faster), Q / E down and up, arrows or the
// right mouse button look. Z / C move the sun or the softbox, Space stops what
// moves by itself.

// Functions see what they are given only, so the state travels as `this`.
let demo = #{
    scene: "",
    eye: [0.0, 2.0, 0.0],
    yaw: 0.0,
    pitch: 0.0,
    mouse: [0.0, 0.0],
    clock: 0.0,
    moving: true,
    strings: [],
    swarms: [],
    softbox_angle: -40.0,
    frames: 0,
    elapsed: 0.0,
    fps: 0,
    panel: true,
};

fn scenes() {
    [
        #{ key: "1", name: "Hall", path: "scenes/hall.soxscene" },
        #{ key: "2", name: "Market", path: "scenes/market.soxscene" },
        #{ key: "3", name: "Studio", path: "scenes/studio.soxscene" },
    ]
}

fn effects() {
    [
        #{ key: "g", option: "gi", name: "Global illumination" },
        #{ key: "b", option: "gi_multibounce", name: "More than one bounce", needs: "gi" },
        #{ key: "h", option: "rt_shadows", name: "Ray traced shadows" },
        #{ key: "r", option: "rt_reflections", name: "Ray traced reflections" },
        #{ key: "l", option: "stochastic_lights", name: "Lights by sampling", needs: "rt_shadows" },
    ]
}

// How the rays are spent, whatever effect they are for.
fn ray_options() {
    [
        #{ key: "n", option: "adaptive_rays", name: "Rays by need" },
        #{ key: "v", option: "show_rays", name: "Show the rays" },
    ]
}

fn update(dt) {
    for scene in scenes() {
        if key_just_pressed(scene.key) {
            load_scene(scene.path);
            return;
        }
    }
    // Nothing to do until the first scene is in the world.
    if find_by_name("camera") == 0 { return; }
    if scene_changed() || demo.scene == "" { demo.enter(); }
    switch_effects();
    demo.fly(dt);
    demo.animate(dt);
    demo.show(dt);
}

// The camera starts where the scene has it.
fn enter() {
    for scene in scenes() {
        if current_scene() == scene.path { this.scene = scene.name; }
    }
    let camera = find_by_name("camera");
    let ahead = get_forward(camera);
    this.eye = get_translation(camera);
    this.yaw = atan(-ahead[0], -ahead[2]).to_degrees();
    this.pitch = asin(ahead[1]).to_degrees();
    this.strings = [];
    this.swarms = [];
    if this.scene == "Market" {
        for i in 0..60 { this.strings.push(find_by_name("string " + i)); }
        for i in 0..6 {
            let e = find_by_name("swarm " + i);
            this.swarms.push(#{ entity: e, home: get_translation(e) });
        }
    }
}

fn switch_effects() {
    for effect in effects() + ray_options() {
        if key_just_pressed(effect.key) {
            set_graphics(effect.option, !get_graphics(effect.option));
        }
    }
    if key_just_pressed("t") {
        let on = true;
        for effect in effects() {
            if get_graphics(effect.option) { on = false; }
        }
        for effect in effects() { set_graphics(effect.option, on); }
    }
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
    let up = axis("q", "e");
    let step = dt * if key_pressed("shift") { 14.0 } else { 4.0 };
    let x = this.eye[0] + (aim[0] * f + right[0] * s) * step;
    let y = (this.eye[1] + (aim[1] * f + up) * step).max(0.2);
    let z = this.eye[2] + (aim[2] * f + right[2] * s) * step;
    this.eye = [x, y, z];
    let camera = find_by_name("camera");
    set_translation(camera, x, y, z);
    look_at(camera, x + aim[0], y + aim[1], z + aim[2]);
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}

fn animate(dt) {
    if key_just_pressed("space") { this.moving = !this.moving; }
    if this.moving { this.clock += dt; }
    let clock = this.clock;
    let push = axis("z", "c");

    if this.scene == "Hall" && push != 0.0 {
        set_time_of_day((get_time_of_day() + push * 0.9 * dt).max(7.0).min(11.4));
    }
    if this.scene == "Market" {
        for i in 0..this.strings.len() {
            set_euler(this.strings[i], 7.0 * sin(clock * 0.9 + i * 0.45), 0.0, 1.2 * sin(clock * 0.6 + i));
        }
        for i in 0..this.swarms.len() {
            let swarm = this.swarms[i];
            let home = swarm.home;
            let t = clock * 0.35 + i * 1.3;
            set_translation(swarm.entity, home[0] + 1.5 * sin(t), home[1] + 0.4 * sin(t * 2.3), home[2] + 2.5 * cos(t));
            set_euler(swarm.entity, 0.0, clock * 40.0 + i * 60.0, 0.0);
        }
    }
    if this.scene == "Studio" {
        this.softbox_angle += push * 40.0 * dt;
        if this.moving && push == 0.0 { this.softbox_angle += 14.0 * dt * cos(clock * 0.35); }
        this.softbox_angle = this.softbox_angle.max(-80.0).min(80.0);
        let a = this.softbox_angle.to_radians();
        let softbox = find_by_name("softbox");
        set_translation(softbox, sin(a) * 5.6, 4.4, cos(a) * 5.6);
        look_at(softbox, 0.0, 0.9, -0.3);
    }
}

fn show(dt) {
    this.frames += 1;
    this.elapsed += dt;
    if this.elapsed >= 0.5 {
        this.fps = (this.frames / this.elapsed).round().to_int();
        this.frames = 0;
        this.elapsed = 0.0;
    }
    if key_just_pressed("p") { this.panel = !this.panel; }
    if !this.panel { return; }
    hud_rect(20.0, 20.0, 400.0, 346.0, 0.0, 0.0, 0.0, 0.55);
    hud_text(36.0, 32.0, 24.0, this.scene + "   " + this.fps + " fps");
    let y = 72.0;
    for effect in effects() + ray_options() {
        let on = get_graphics(effect.option);
        let waits = on && effect.contains("needs") && !get_graphics(effect.needs);
        let state = if waits { "waits" } else if on { "on" } else { "off" };
        let c = if waits { [0.9, 0.75, 0.3] } else if on { [0.45, 1.0, 0.55] } else { [1.0, 0.5, 0.45] };
        hud_text(36.0, y, 20.0, effect.key.to_upper() + "   " + effect.name);
        hud_text_color(350.0, y, 20.0, c[0], c[1], c[2], 1.0, state);
        y += 28.0;
    }
    let rays = (traced_rays() / 10000.0).round() / 100.0;
    hud_text(36.0, y, 20.0, "Rays in a frame");
    hud_text(350.0, y, 20.0, rays + " M");
    y += 28.0;
    hud_text(36.0, y + 6.0, 20.0, "T   all on / all off      P   hide");
    hud_text(36.0, y + 34.0, 20.0, "1 Hall   2 Market   3 Studio");
}
