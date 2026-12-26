// Goes gently back and forth around its place: the surface of the river.

// How far it gets, in world units.
export let far = [0.5, 0.0];
export let seconds = 5.0;

let home = [0.0, 0.0];
let time = 0.0;

fn start() { home = get_position_2d(me()); }

fn update(dt) {
    time += dt;
    let turn = time / seconds * 6.2832;
    set_position_2d(me(), home[0] + sin(turn) * far[0], home[1] + sin(turn * 1.7) * far[1]);
}
