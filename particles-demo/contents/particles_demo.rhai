// 1-4 switch the effects on and off, up / down feed the fire, C changes its
// color, left / right turn the sparks, A / D move the cloud, Space sets off
// an explosion. The rocket flies by itself.

const ROCKET_SPEED = 0.75;
const NOZZLE_SPEED = 110.0;
const NOZZLE_LIMIT = 100.0;
const CLOUD_SPEED = 5.0;
const CLOUD_LIMIT = 9.0;
const EXPLOSION_SECONDS = 5.0;

const FIRE_SPEED = 0.8;
const FIRE_SMALLEST = 0.3;
const FIRE_LARGEST = 1.6;
// Factors on the red, green and blue of the flames and of their light.
const FIRE_COLORS = [[1.0, 1.0, 1.0], [0.15, 0.9, 9.0], [0.2, 2.6, 0.8]];

let effects = [
    #{ key: "1", on: true, name: "campfire" },
    #{ key: "3", on: true, name: "sparks" },
    #{ key: "4", on: true, name: "cloud" },
];
let smoke = true;
let fire_size = 1.0;
let fire_color = 0;
let explosions = [];
let nozzle_angle = -35.0;
let rocket_angle = 0.0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1: fire   2: smoke   3: sparks   4: rain   Up/Down: feed the fire   C: its color   Left/Right: turn the sparks   A/D: move the cloud   Space: explosion",
                 24.0, "bottom", 0.0, -40.0, 1860.0, 40.0);
}

fn update(dt) {
    for i in 0..effects.len() {
        let effect = effects[i];
        if key_just_pressed(effect.key) {
            effect.on = !effect.on;
            let emitter = find_by_name(effect.name);
            if effect.on { fx_play(emitter); } else { fx_stop(emitter); }
            effects[i] = effect;
        }
    }

    // The effect is one, its emitters are reached by name.
    let campfire = find_by_name("campfire");
    if key_just_pressed("2") {
        smoke = !smoke;
        fx_set(campfire, "smoke.rate", if smoke { 1.0 } else { 0.0 });
    }
    let feed = 0.0;
    if key_pressed("up") { feed += FIRE_SPEED * dt; }
    if key_pressed("down") { feed -= FIRE_SPEED * dt; }
    if feed != 0.0 {
        fire_size = (fire_size + feed).max(FIRE_SMALLEST).min(FIRE_LARGEST);
        for name in ["fire.size", "fire.speed", "embers.rate", "glow.light"] {
            fx_set(campfire, name, fire_size);
        }
    }
    if key_just_pressed("c") {
        fire_color = (fire_color + 1) % FIRE_COLORS.len();
        let color = FIRE_COLORS[fire_color];
        for name in ["fire", "glow", "embers"] {
            fx_set(campfire, name + ".red", color[0]);
            fx_set(campfire, name + ".green", color[1]);
            fx_set(campfire, name + ".blue", color[2]);
        }
    }

    if key_pressed("left") { nozzle_angle += NOZZLE_SPEED * dt; }
    if key_pressed("right") { nozzle_angle -= NOZZLE_SPEED * dt; }
    nozzle_angle = nozzle_angle.max(-NOZZLE_LIMIT).min(NOZZLE_LIMIT);
    for name in ["nozzle", "sparks"] {
        set_euler(find_by_name(name), 0.0, 0.0, nozzle_angle);
    }

    let push = 0.0;
    if key_pressed("d") { push += CLOUD_SPEED * dt; }
    if key_pressed("a") { push -= CLOUD_SPEED * dt; }
    if push != 0.0 {
        let cloud = find_by_name("cloud");
        let at = get_translation(cloud);
        set_translation(cloud, (at[0] + push).max(-CLOUD_LIMIT).min(CLOUD_LIMIT), at[1], at[2]);
    }

    // One smooth loop, nose first.
    rocket_angle += ROCKET_SPEED * dt;
    let rocket = find_by_name("rocket");
    let here = rocket_at(rocket_angle);
    let ahead = rocket_at(rocket_angle + 0.05);
    set_translation(rocket, here[0], here[1], here[2]);
    look_at(rocket, ahead[0], ahead[1], ahead[2]);

    if key_just_pressed("space") {
        let blast = spawn_entity("entities/explosion.soxentity", 0.0, 0.4, 4.0);
        explosions.push(#{ entity: blast, left: EXPLOSION_SECONDS });
    }
    for i in 0..explosions.len() {
        explosions[i].left -= dt;
    }
    for old in explosions.filter(|x| x.left <= 0.0) {
        despawn(old.entity);
    }
    explosions.retain(|x| x.left > 0.0);
}

// A flattened loop behind the other effects.
fn rocket_at(angle) {
    let radius = 9.0;
    let height = 5.6;
    [
        cos(angle) * radius,
        height + sin(angle * 2.0) * 0.9,
        sin(angle) * radius * 0.5 - 3.0,
    ]
}
