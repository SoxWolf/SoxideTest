// Pictures of the places of the level, as the player sees them.

const TIMEOUT = 300;
const WINDOW = [1280, 720];

// The hero at a place, once the camera has come along.
fn look_at(x, y, name) {
    let hero = entity("hero");
    set_position_2d(hero, x, y);
    wait(1.5);
    screenshot(name);
}

fn test_start() { look_at(4.0, 3.5, "start"); }

fn test_hill() { look_at(13.4, 6.5, "hill"); }

fn test_crates() { look_at(20.3, 3.5, "crates"); }

// What digging leaves, with a crate that fell in.
fn test_hole() {
    set_position_2d(entity("hero"), 21.5, 7.6);
    let level = entity("level");
    for x in [21, 22] {
        for y in [1, 2] { tile_set(level, 1, x, y, -1); }
        for y in [2, 3] { tile_set(level, 2, x, y, -1); }
    }
    wait(1.5);
    screenshot("hole");
}

fn test_gate() { look_at(27.8, 3.5, "gate"); }

fn test_seesaw() { look_at(33.0, 5.0, "seesaw"); }

fn test_river() {
    let ferry = entity("ferry");
    wait_until(|| get_position_2d(ferry)[0] < 39.6, 12);
    set_position_2d(entity("hero"), 39.5, 3.6);
    wait(2.0);
    screenshot("river");
}

fn test_basket() {
    for i in 0..4 {
        let ball = spawn_entity("entities/ball.soxentity");
        set_position_2d(ball, 59.2 + (i % 2) * 0.5, 10.5 + i);
    }
    look_at(56.6, 8.5, "basket");
}
