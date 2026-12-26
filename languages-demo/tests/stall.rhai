const TIMEOUT = 60;
const WINDOW = [1600, 900];

fn test_every_language_has_every_text() {
    for code in languages() {
        check(set_language(code), code);
        wait_frames(2);
        for key in ["shop.title", "shop.buy", "shop.hint", "shop.bought", "shop.poor", "sign.shop", "item.cloak"] {
            check(tr(key) != key, code + " lacks " + key);
        }
    }
}

fn test_buying_costs_coins() {
    set_language("it");
    wait(0.7);
    check_eq(ui_text("coins"), "30 monete");
    click_ui("bread/buy");
    wait(0.4);
    check_eq(ui_text("coins"), "28 monete");
    check(ui_visible("toast"), "no message");
}

fn test_the_list_scrolls_to_what_costs_too_much() {
    set_language("en");
    ui_scroll_to("goods", 420.0);
    wait(0.7);
    click_ui("sword/buy");
    wait(0.4);
    check_eq(ui_text("coins"), "30 coins");
    check_eq(ui_text("toast text"), "@shop.poor");
}

fn test_the_camera_steps_aside_for_the_mirrored_window() {
    let camera = find_by_name("camera");
    set_language("en");
    wait(2.0);
    check(get_translation(camera)[0] < -1.0, "the window hides the stall in English");
    set_language("ar");
    wait(2.0);
    check(get_translation(camera)[0] > 1.0, "the window hides the stall in Arabic");
}
