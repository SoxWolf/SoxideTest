// Pictures of the court and of the players.
const TIMEOUT = 240;
const WINDOW = [960, 540];

fn host() {
    wait_frames(2);
    ui_set_text("name", "Ann");
    click_ui("host");
    wait_until(|| data_get("board", []).len() == 1, 2);
    data_get("my pawn")
}

fn test_the_first_screen() {
    wait(0.3);
    screenshot("first");
}

fn test_a_match() {
    host();
    wait(1.0);
    press("w");
    wait(0.6);
    screenshot("match");
}

fn test_a_throw() {
    host();
    wait(1.0);
    tap("f");
    wait(0.15);
    screenshot("throw");
}

fn test_four_players() {
    let everybody = [host()];
    for color in ["blue", "green", "yellow"] {
        everybody.push(spawn_entity("players/" + color + ".soxentity", 0.0, 1.0, 0.0));
    }
    press("s"); // the first one listens to the keys
    let x = -1.35;
    for one in everybody {
        set_translation(one, x, 1.0, 0.6 + 0.5 * abs(x));
        mover_input(one, 0.1, 1.0);
        x += 0.9;
    }
    wait(0.45);
    despawn(entity("camera"));
    spawn_camera(-0.5, 1.5, 7.6, 0.1, 1.45, 0.0);
    wait_frames(3);
    screenshot("four");
}
