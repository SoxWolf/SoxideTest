// A gecko that is always after the nearest butterfly. Its goal flies; the
// engine takes it to the surface next to it.

fn start() {
    add_tag(me(), "Gecko");
    nav3d_goal_tag(me(), "Butterfly");
}
