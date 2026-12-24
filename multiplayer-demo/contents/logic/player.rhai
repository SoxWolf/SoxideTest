// On every player, on every computer.

let body = #{ e: 0, was: (), speed: 0.0, throwing: 0.0 };

// How the body moves is worked out here, from where the player goes: nothing
// of it travels through the network.
fn update(dt) {
    if body.e == 0 {
        // On who joined, a player can arrive before its parts.
        let parts = children_of(me());
        if parts.len() == 0 { return; }
        body.e = parts[0];
    }
    let at = get_translation(me());
    if body.was != () && dt > 0.0 {
        let x = at[0] - body.was[0];
        let z = at[2] - body.was[2];
        let soft = 1.0 - exp(-15.0 * dt);
        body.speed += (sqrt(x * x + z * z) / dt - body.speed) * soft;
    }
    body.was = at;
    body.throwing -= dt;
    let clip = if body.speed > 0.8 { "jog" } else if body.throwing > 0.0 { "throw" } else { "idle" };
    if anim_clip(body.e) != clip { anim_play(body.e, clip); }
}

// From the host, through the network.
fn on_net_hit() { flash(); }
fn on_net_threw() { threw(); }

// Red light for a moment. It is spawned here only: each computer shows its
// own.
fn flash() {
    let at = get_translation(me());
    spawn_entity("entities/flash.soxentity", at[0], at[1] + 0.8, at[2]);
}

fn threw() { body.throwing = 0.55; }
