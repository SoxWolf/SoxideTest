// The player at this computer: keys, camera, chat, what the screen says. The
// same for the host and for who joined.

let me = #{ eye: [0.0, 4.2, 15.5], talking: false };

// What the host tells. It writes its own copy directly (host.rhai).
fn on_net_board(rows) { data_set("board", rows); }
fn on_net_bag(coins) { data_set("bag", coins); }
fn on_net_news(line) {
    let news = data_get("news", []);
    news.push(line);
    data_set("news", news);
}

fn update(dt) {
    let state = net_state();
    if state == "offline" { return; }
    show(state);
    if state == "joining" { return; }
    let hosting = state == "hosting";
    // Zero until the host's answer is here.
    let pawn = if hosting { data_get("my pawn", 0) } else { net_own_entity() };
    if me.talking {
        me.talk(hosting);
    } else if key_just_pressed("enter") || key_just_pressed("t") {
        me.talking = true;
        ui_set_visible("talk", true);
        ui_set_text("words", "");
    }
    if is_alive(pawn) {
        move(pawn, hosting, me.talking);
        me.watch(pawn, dt);
    }
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}

fn move(pawn, hosting, talking) {
    let x = 0.0;
    let z = 0.0;
    let jump = false;
    if !talking {
        x = axis("a", "d") + axis("left", "right");
        z = axis("w", "s") + axis("up", "down");
        jump = key_just_pressed("space");
        if key_just_pressed("f") || (mouse_just_pressed("left") && !ui_pointer_over_ui()) {
            ask("throw", 0, hosting);
        }
    }
    let long = sqrt(x * x + z * z);
    if long > 1.0 { x /= long; z /= long; }
    if hosting {
        mover_input(pawn, x, z);
        if jump { mover_jump(pawn); }
    } else {
        // Moves the player here at once, and on the host.
        net_send_input(x, z, jump);
    }
}

fn ask(what, value, hosting) {
    if hosting {
        let wishes = data_get("wishes", []);
        wishes.push([what, value]);
        data_set("wishes", wishes);
    } else {
        net_send(what, value);
    }
}

fn talk(hosting) {
    // The key that opened the line is not its first letter.
    if ui_focused() != "words" { ui_focus("words"); return; }
    let done = ui_clicked("words");
    if done && ui_text("words") != "" { ask("say", ui_text("words"), hosting); }
    if done || key_just_pressed("escape") {
        this.talking = false;
        ui_set_visible("talk", false);
    }
}

fn watch(pawn, dt) {
    let at = get_translation(pawn);
    let soft = 1.0 - exp(-6.0 * dt);
    let want = [at[0] * 0.8, at[1] + 5.4, at[2] * 0.8 + 9.0];
    for i in 0..3 { this.eye[i] += (want[i] - this.eye[i]) * soft; }
    let camera = find_by_name("camera");
    let eye = this.eye;
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, eye[0], eye[1] - 4.6, eye[2] - 9.6);
}

fn show(state) {
    for color in ["red", "blue", "green", "yellow"] {
        let here = data_get("board", []).filter(|r| r.color == color);
        ui_set_visible(color + " plate", here.len() > 0);
        for r in here {
            ui_set_text(color + " name", r.name);
            ui_set_text(color + " wins", "" + r.wins + if r.wins == 1 { " win" } else { " wins" });
            ui_set_value(color + " health", r.hp.to_float());
        }
    }
    let bag = data_get("bag", 0);
    ui_set_text("bag", "Your bag: " + bag + if bag == 1 { " coin" } else { " coins" });
    let news = data_get("news", []);
    for i in 0..6 {
        let n = news.len() - 6 + i;
        ui_set_text("news" + i, if n >= 0 { news[n] } else { "" });
    }
    ui_set_text("connection", if state == "hosting" {
        "You host on port 7777, " + net_peer_count() + " joined"
    } else if state == "joining" {
        "The connection is lost, trying again ..."
    } else {
        "Joined, " + net_rtt().to_int() + " ms to the host and back"
    });
}
