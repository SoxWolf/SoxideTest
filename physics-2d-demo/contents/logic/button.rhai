// A trigger that keeps a door open while anything is on it.

export let door = "door";

fn update(dt) {
    let pressed = touching_2d(me()).len() > 0;
    script_set(find_by_name(door), "open", pressed);
    set_scale_2d(me(), 1.0, if pressed { 0.4 } else { 1.0 });
}
