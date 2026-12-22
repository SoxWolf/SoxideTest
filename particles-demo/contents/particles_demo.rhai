// 1-4 switch the effects on and off, left / right turn the sparks, A / D
// move the cloud, Space sets off an explosion. The rocket flies by itself.

const ROCKET_SPEED = 0.75;
const NOZZLE_SPEED = 110.0;
const NOZZLE_LIMIT = 100.0;
const CLOUD_SPEED = 5.0;
const CLOUD_LIMIT = 9.0;
const EXPLOSION_SECONDS = 5.0;

let groups = [
    #{ key: "1", on: true, emitters: ["fire", "fire glow", "embers"] },
    #{ key: "2", on: true, emitters: ["smoke"] },
    #{ key: "3", on: true, emitters: ["sparks", "sparks glow"] },
    #{ key: "4", on: true, emitters: ["cloud", "rain"] },
];
let explosions = [];
let nozzle_angle = -35.0;
let rocket_angle = 0.0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1: fire   2: smoke   3: sparks   4: rain   Left/Right: turn the sparks   A/D: move the cloud   Space: explosion",
                 26.0, "bottom", 0.0, -40.0, 1700.0, 40.0);
}

fn update(dt) {
    for i in 0..groups.len() {
        let group = groups[i];
        if key_just_pressed(group.key) {
            group.on = !group.on;
            for name in group.emitters {
                let emitter = find_by_name(name);
                if group.on { fx_play(emitter); } else { fx_stop(emitter); }
            }
            groups[i] = group;
        }
    }

    if key_pressed("left") { nozzle_angle += NOZZLE_SPEED * dt; }
    if key_pressed("right") { nozzle_angle -= NOZZLE_SPEED * dt; }
    nozzle_angle = nozzle_angle.max(-NOZZLE_LIMIT).min(NOZZLE_LIMIT);
    for name in ["nozzle", "sparks", "sparks glow"] {
        set_euler(find_by_name(name), 0.0, 0.0, nozzle_angle);
    }

    let push = 0.0;
    if key_pressed("d") { push += CLOUD_SPEED * dt; }
    if key_pressed("a") { push -= CLOUD_SPEED * dt; }
    if push != 0.0 {
        for name in ["cloud", "rain"] {
            let e = find_by_name(name);
            let at = get_translation(e);
            set_translation(e, (at[0] + push).max(-CLOUD_LIMIT).min(CLOUD_LIMIT), at[1], at[2]);
        }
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
        for child in children_of(old.entity) { despawn(child); }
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
