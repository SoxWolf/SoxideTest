// 1-3 look at the guitar, the portrait and the glass. M shows the same things
// with and without the new materials. Z / C turn the lamp round the head,
// Space stops it or lets it go round by itself. The mouse wheel or W / S come closer,
// arrows or the right mouse button go round.

// Functions see what they are given only, so the state travels as `this`.
let demo = #{
    stand: 0,
    around: 0.0,
    height: 0.0,
    away: 0.0,
    mouse: [0.0, 0.0],
    lamp: 212.0,
    moving: true,
    plain: false,
    ready: false,
    panel: true,
};

// `home`: where its two versions stand. `front`: how far before the middle it is sharp.
// `blur`: the f-number of the lens.
fn stands() {
    [
        #{ name: "Paint", part: "guitar", home: [2.75, 0.0, -2.85], aim: [2.95, 0.60, -2.8], around: -20.0, height: 9.0, away: 1.6, front: 0.0, blur: 4.0,
           about: ["Clear varnish over blue paint with metal flakes.", "Without: the same paint, no varnish."] },
        #{ name: "Skin and hair", part: "portrait", home: [0.1, 0.0, 0.3], aim: [0.1, 1.55, 0.3], around: -14.0, height: 1.0, away: 0.62, front: 0.09, blur: 5.6,
           about: ["Light enters the skin and shines through the ears;", "highlights run across the strands of the hair."] },
        #{ name: "Glass", part: "glass", home: [-3.25, 0.746, 0.75], aim: [-3.23, 0.86, 0.73], around: 62.0, height: 9.0, away: 0.62, front: 0.0, blur: 5.6,
           about: ["Blown, cut, tinted and frosted glass, a crystal ball", "and a diamond. Without: surfaces that bend nothing."] },
    ]
}

fn update(dt) {
    if find_by_name("camera") == 0 { return; }
    if !demo.ready {
        demo.ready = true;
        demo.visit(0);
        demo.dress();
    }
    for i in 0..3 {
        if key_just_pressed(`${i + 1}`) { demo.visit(i); }
    }
    if key_just_pressed("m") {
        demo.plain = !demo.plain;
        demo.dress();
    }
    if key_just_pressed("space") { demo.moving = !demo.moving; }
    if key_just_pressed("p") { demo.panel = !demo.panel; }
    demo.look(dt);
    demo.turn(dt);
    if demo.panel { demo.show(); }
}

fn visit(i) {
    let stand = stands()[i];
    this.stand = i;
    this.around = stand.around;
    this.height = stand.height;
    this.away = stand.away;
}

// Both versions of every stand are in the scene, one of them underground.
fn dress() {
    for stand in stands() {
        let h = stand.home;
        let shown = if this.plain { "plain" } else { "new" };
        for kind in ["new", "plain"] {
            let y = if kind == shown { h[1] } else { -30.0 };
            set_translation(find_by_name(stand.part + " " + kind), h[0], y, h[2]);
        }
    }
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}

fn look(dt) {
    this.around += axis("left", "right") * 70.0 * dt;
    this.height += axis("down", "up") * 40.0 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        this.around -= (now[0] - this.mouse[0]) * 0.25;
        this.height += (now[1] - this.mouse[1]) * 0.25;
    }
    this.mouse = now;
    this.height = this.height.max(-20.0).min(75.0);
    let stand = stands()[this.stand];
    let closer = 1.0 - axis("s", "w") * 1.2 * dt - mouse_wheel() * 0.08;
    this.away = (this.away * closer).max(stand.away * 0.35).min(stand.away * 2.0);

    let a = this.around.to_radians();
    let b = this.height.to_radians();
    let aim = stand.aim;
    let camera = find_by_name("camera");
    set_translation(camera,
        aim[0] + this.away * sin(a) * cos(b),
        (aim[1] + this.away * sin(b)).max(0.05),
        aim[2] + this.away * cos(a) * cos(b));
    look_at(camera, aim[0], aim[1], aim[2]);
    set_post(camera, "depth_of_field.enabled", true);
    set_post(camera, "depth_of_field.focus_distance", this.away - stand.front);
    set_post(camera, "depth_of_field.f_stop", stand.blur);
}

fn turn(dt) {
    let push = axis("z", "c");
    this.lamp += push * 80.0 * dt;
    if this.moving && push == 0.0 { this.lamp += 18.0 * dt; }
    let a = this.lamp.to_radians();
    let head = stands()[1].aim;
    set_translation(find_by_name("lamp"), head[0] + sin(a) * 0.6, head[1] + 0.12, head[2] + cos(a) * 0.6);
}

fn show() {
    let stand = stands()[this.stand];
    hud_rect(20.0, 20.0, 560.0, 176.0, 0.0, 0.0, 0.0, 0.55);
    hud_text(36.0, 32.0, 24.0, stand.name);
    if this.plain {
        hud_text_color(300.0, 34.0, 20.0, 1.0, 0.5, 0.45, 1.0, "plain material");
    } else {
        hud_text_color(300.0, 34.0, 20.0, 0.45, 1.0, 0.55, 1.0, "new material");
    }
    hud_text(36.0, 68.0, 18.0, stand.about[0]);
    hud_text(36.0, 92.0, 18.0, stand.about[1]);
    hud_text(36.0, 128.0, 18.0, "1 Paint   2 Skin and hair   3 Glass   M with / without");
    hud_text(36.0, 154.0, 18.0, "Z C lamp   Arrows look   W S closer   Space stop   P hide");
}
