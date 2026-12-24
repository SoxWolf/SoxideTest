// On every player, on every computer.

// From the host, through the network.
fn on_net_hit() { flash(); }

// Red light for a moment. It is spawned here only: each computer shows its
// own.
fn flash() {
    let at = get_translation(me());
    spawn_entity("entities/flash.soxentity", at[0], at[1] + 0.8, at[2]);
}
