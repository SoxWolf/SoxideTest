// The stall: fills the list, sells, changes language. The texts are in
// languages/*.soxlang, the look of the UI in ui/shop.soxui.

const GOODS = [
    ["apple", 1, [0.8, 0.12, 0.08]], ["bread", 2, [0.7, 0.42, 0.15]],
    ["cheese", 5, [0.95, 0.75, 0.2]], ["honey", 7, [0.95, 0.5, 0.05]],
    ["rope", 4, [0.5, 0.4, 0.25]], ["lamp", 12, [1.0, 0.85, 0.5]],
    ["map", 9, [0.75, 0.68, 0.5]], ["potion", 15, [0.55, 0.15, 0.75]],
    ["shield", 40, [0.3, 0.4, 0.6]], ["sword", 60, [0.65, 0.7, 0.75]],
    ["boots", 18, [0.35, 0.2, 0.1]], ["cloak", 22, [0.1, 0.35, 0.25]]
];

let coins = 30;
let spoken = "";
let rising = [];     // [3D text, seconds it has been there]

fn start() {
    ui_load("ui/shop.soxui");
    for goods in GOODS {
        let id = goods[0];
        let c = goods[2];
        ui_copy("row", id);
        ui_set_text(id + "/name", "@item." + id);
        ui_set_color(id + "/icon", c[0], c[1], c[2], 1.0);
    }
    for code in languages() {
        ui_copy("lang", "lang " + code);
        ui_set_text("lang " + code, language_name(code));
    }
}

// What a script writes itself, unlike an "@key", has to be written again
// when the language changes.
fn write_numbers() {
    ui_set_text("coins", tr("shop.coins", #{ n: coins }));
    for goods in GOODS {
        ui_set_text(goods[0] + "/price", tr("shop.coins", #{ n: goods[1] }));
    }
    for code in languages() {
        let name = "lang " + code;
        if code == language() {
            ui_set_border(name, 3.0, 0.9, 0.45, 0.08, 1.0);
        } else {
            ui_set_border(name, 0.0, 0.0, 0.0, 0.0, 0.0);
        }
    }
}

fn say(text, good) {
    ui_set_text("toast text", text);
    if good { ui_set_color("toast", 0.02, 0.12, 0.05, 0.95); } else { ui_set_color("toast", 0.25, 0.03, 0.02, 0.95); }
    ui_set_visible("toast", true);
    after(1.8, || ui_set_visible("toast", false));
}

fn buy(goods) {
    let price = goods[1];
    if price > coins {
        say("@shop.poor", false);
        return;
    }
    coins -= price;
    write_numbers!();
    say(tr("shop.bought", #{ item: tr("item." + goods[0]) }), true);
    let e = spawn_world_text("-" + price, 0.9, 1.5, 0.4, 0.35);
    set_world_text_color(e, 1.0, 0.7, 0.2, 1.0);
    set_world_text_outline(e, 0.06, 0.1, 0.05, 0.0, 1.0);
    rising.push([e, 0.0]);
}

fn update(dt) {
    for code in languages() {
        if ui_clicked("lang " + code) { set_language(code); }
    }
    if language() != spoken {
        spoken = language();
        write_numbers!();
    }
    for goods in GOODS {
        if ui_clicked(goods[0] + "/buy") { buy!(goods); }
    }
    let still = [];
    for r in rising {
        let t = r[1] + dt;
        if t > 1.2 {
            despawn(r[0]);
        } else {
            set_translation(r[0], 0.9, 1.5 + t * 0.7, 0.4);
            set_world_text_color(r[0], 1.0, 0.7, 0.2, 1.0 - t / 1.2);
            still.push([r[0], t]);
        }
    }
    rising = still;
}
