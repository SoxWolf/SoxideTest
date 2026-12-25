// A puff of smoke that rises, grows and fades, again and again.

// Which part of its way it starts at, 0 to 1.
export let begin = 0.0;
export let seconds = 9.0;
export let height = 2.6;

let home = [0.0, 0.0];
let way = 0.0;

fn start() {
    home = get_position_2d(me());
    way = begin;
}

fn update(dt) {
    way = (way + dt / seconds) % 1.0;
    set_position_2d(me(), home[0] + way * way * 1.8, home[1] + way * height);
    let size = 0.35 + way * 1.1;
    set_scale_2d(me(), size, size);
    sprite_color(me(), 1.0, 1.0, 1.0, min(way * 6.0, 1.0) * (1.0 - way));
}
