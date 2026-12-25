// The hero, the camera, and what the keys do. Everything else has a script
// of its own in logic/.

const SPEED = 7.0;
const JUMP = 13.0;
const THROW = [10.0, 7.0];
const MOST_BALLS = 60;
const START = [4.0, 3.5];
// Layers of level.soxtilemap.
const GROUND = 1;
const GRASS = 2;

let facing = 1.0;
let balls = [];
let scored = -1;

fn start() {
    ui_load("hud.soxui");
}

fn update(dt) {
    let hero = find_by_name("hero");
    let at = get_position_2d(hero);

    let run = 0.0;
    if key_pressed("d") || key_pressed("right") { run += 1.0; }
    if key_pressed("a") || key_pressed("left") { run -= 1.0; }
    let floor = body_on_floor(hero);
    let up = body_velocity(hero)[1];
    if floor && key_just_pressed("space") { up = JUMP; }
    body_set_velocity(hero, run * SPEED, up);
    body_drop_through(hero, key_pressed("s") || key_pressed("down"));
    if run != 0.0 { facing = run; }
    show_hero(hero, facing, floor, run, up);

    if key_just_pressed("f") {
        balls.push(throw_ball(at, facing, THROW));
        if balls.len() > MOST_BALLS { despawn(balls.remove(0)); }
    }
    if key_just_pressed("e") { dig(at, GROUND, GRASS); }
    if key_just_pressed("g") {
        let down = gravity_2d()[1] < 0.0;
        set_gravity_2d(0.0, if down { 6.0 } else { -30.0 });
    }
    if key_just_pressed("r") {
        set_gravity_2d(0.0, -30.0);
        balls = [];
        load_scene("scenes/playground.soxscene");
    }
    // In the river, or out through a hole.
    if at[1] < 1.9 && at[0] > 38.0 && at[0] < 50.0 || at[1] < -4.0 {
        set_position_2d(hero, START[0], START[1]);
        body_set_velocity(hero, 0.0, 0.0);
    }
    follow(at, dt);

    let now = script_get(find_by_name("goal"), "balls");
    if now != scored {
        scored = now;
        ui_set_text("scored", "" + scored);
    }
}

// Functions called from here see only what they are given.

fn show_hero(hero, facing, floor, run, up) {
    sprite_flip(hero, facing < 0.0, false);
    let clip = if !floor { if up > 0.0 { "jump" } else { "fall" } }
               else if run != 0.0 { "run" } else { "idle" };
    sprite_play(hero, clip);
}

fn throw_ball(at, facing, speed) {
    let ball = spawn_entity("entities/ball.soxentity");
    set_position_2d(ball, at[0] + facing * 0.7, at[1] + 0.3);
    set_velocity_2d(ball, facing * speed[0], speed[1]);
    set_spin_2d(ball, facing * -360.0);
    ball
}

// Takes away the tile under the feet. What lay on it falls.
fn dig(at, GROUND, GRASS) {
    let level = find_by_name("level");
    let below = at[1] - 0.7;
    if tile_solid(at[0], below) {
        let cell = tile_cell(level, at[0], below);
        tile_set(level, GROUND, cell[0], cell[1], -1);
        // The grass that grew on it, which reaches into the cell above.
        tile_set(level, GRASS, cell[0], cell[1], -1);
        tile_set(level, GRASS, cell[0], cell[1] + 1, -1);
    }
}

fn follow(at, dt) {
    let camera = find_by_name("camera");
    let from = get_position_2d(camera);
    let x = min(max(at[0], 10.67), 53.33);
    let ease = 1.0 - exp(-8.0 * dt);
    set_position_2d(camera, from[0] + (x - from[0]) * ease, 6.5);
}
