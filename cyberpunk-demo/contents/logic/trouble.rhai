// Left mouse button or Space from a view: a shot. G: a blast. Whatever can
// break does, chips fly, people behind it walk on: they are used to it.

// What a shot does to what it hits.
export let damage = 60.0;

const SMOKE = 6.0; // seconds a cloud of dust is kept
let clouds = [];
let clock = 0.0;

fn update(dt) {
    clock += dt;
    if mouse_just_pressed("left") { shoot!(0.7, damage, 4.0, 40); }
    if key_just_pressed("g") { shoot!(4.5, 420.0, 9.0, 900); }
    // Nerves calm down.
    let trouble = audio_param_get("trouble");
    if trouble > 0.0 { audio_param("trouble", (trouble - 7.0 * dt).max(0.0)); }
    let puffs = 0;
    for b in breaks() {
        if puffs < 2 && b.volume > 0.02 { cloud!("dust", b.x, b.y, b.z); puffs += 1; }
    }
    for c in clouds { if clock > c.ends { despawn(c.entity); } }
    clouds = clouds.filter(|c| c.ends > clock);
}

fn shoot(radius, harm, push, chips) {
    let eye = find_by_name("camera");
    let at = get_translation(eye);
    let way = get_forward(eye);
    // Past the heroine, who stands before the camera.
    let near = 3.0;
    let seen = raycast(at[0] + way[0] * near, at[1] + way[1] * near, at[2] + way[2] * near, way[0], way[1], way[2], 160.0);
    if seen == () { return; }
    let p = seen.point;
    explosion(p[0] - way[0] * 0.15, p[1] + 0.05, p[2] - way[2] * 0.15, radius, harm, push);
    rubble(p[0] - way[0] * 0.1, p[1] + 0.1, p[2] - way[2] * 0.1, chips, #{ material: "materials/concrete dark.soxmaterial", vx: -way[0] * push * 0.4, vy: 2.0, vz: -way[2] * push * 0.4, scatter: 0.5, smallest: 0.01, largest: 0.05 });
    audio_param("trouble", (audio_param_get("trouble") + if radius > 2.0 { 70.0 } else { 14.0 }).min(100.0));
    play_sound_at(if radius > 2.0 { "sounds/blast.soxsound" } else { "sounds/shot.soxsound" }, p[0], p[1], p[2]);
    if radius > 2.0 { cloud!("explosion", p[0], p[1] + 0.3, p[2]); }
}

fn cloud(name, x, y, z) { clouds.push(#{ entity: spawn_entity(`entities/${name}.soxentity`, x, y, z), ends: clock + SMOKE }); }
