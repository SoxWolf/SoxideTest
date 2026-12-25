// The first screen: a name, "Host" or "Join", and why it did not work.

let menu = #{
    screen: "",
    // The host knows who this is. Said again after a lost connection, since
    // the host has taken the player away by then.
    greeted: false,
};

fn port() { 7777 }

fn start() {
    data_set("my name", "");
    data_set("address", "127.0.0.1:" + port());
}

fn update(dt) {
    let state = net_state();
    if state == "offline" || (state == "joining" && menu.screen != "game") {
        menu.first_screen(state);
        return;
    }
    if menu.screen != "game" {
        ui_load("ui/game.soxui");
        menu.screen = "game";
    }
    if state != "joined" {
        menu.greeted = false;
    } else if !menu.greeted {
        menu.greeted = net_send("hello", data_get("my name"));
    }
    if ui_clicked("leave") { net_leave(); }
}

fn first_screen(state) {
    if this.screen != "start" {
        ui_load("ui/start.soxui");
        ui_set_text("name", data_get("my name"));
        ui_set_text("address", data_get("address"));
        this.screen = "start";
        this.greeted = false;
        data_set("news", []);
        data_set("board", []);
        data_set("bag", 0);
    }
    ui_set_text("status", if state == "joining" {
        "Looking for the host at " + data_get("address") + " ..."
    } else {
        net_error()
    });
    if ui_clicked("host") {
        this.remember();
        net_host(port());
    }
    if ui_clicked("join") || ui_clicked("address") {
        this.remember();
        net_join(data_get("address"));
    }
}

fn remember() {
    data_set("my name", ui_text("name"));
    data_set("address", ui_text("address"));
}
