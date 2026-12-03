# Studio integration and functional verification

Read only when importing, equipping, animating, or connecting weapons to Roblox gameplay.

## Discover the existing contract

Inspect the actual project before naming or creating anything. Identify:

- Weapon registry, default selection, availability/ownership rules, and settings.
- Grip/Handle, model pivot, muzzle attachment, barrel direction, and scale convention.
- Loaded-projectile meshes, moving groups, joints, and reload endpoints.
- First-person clone, third-person model, and which system owns each transform.
- Equip/fire/reload requests, server ammunition and cooldown state, hit detection.
- Existing sound, visual effects, UI theme, selector/shop, and debug bridges.

Back up changed scripts and models without leaving executable duplicate scripts running. Retain existing gear balance and progression unless changing them is part of the request.

Do not copy another project's place IDs, uploaded asset IDs, script paths, API keys, or naming contract into a new game. Find the current values. Do not assume six weapons, a three-round capacity, or a particular selector key.

## Import and verify the resulting geometry

Use the available supported import/upload path. Record file hashes and returned IDs so a failed insertion is not mistaken for a failed upload and retried as duplicate assets. Reuse approved uploads where appropriate.

A direct package load once returned HTTP 403 even though the supported Studio asset-insertion tool succeeded. Treat this as a troubleshooting option, not a guarantee: inspect the failure, active account, asset state, and legitimate use permissions. Do not bypass permissions.

Verify visible meshes and textures, axes, dimensions, pivots, and separate groups after import. Blender and Roblox conversions must happen once, to body and attachments alike. Roblox Model scale carries state: inspect both actual dimensions and `GetScale()` before runtime `ScaleTo()` calls, so normalization is not undone.

Configure held render parts so they do not anchor, collide with, or obstruct the player and their own aim queries. Weld or rig static and moving parts according to the existing system. Preserve texture and material data when cloning a projectile or a viewmodel.

## Make the projectile actually leave the weapon

At the accepted firing event, copy or release the matching loaded projectile mesh, hide the loaded copy for the appropriate chamber state, and move the fired mesh along the shot trajectory. Keep the body and pump attached.

Use a root transform at the muzzle with a known forward axis. Preserve every projectile mesh's offset relative to that root:

```
piece_offset = inverse(launch_root_at_rest) * piece_world_at_rest
piece_world_now = moving_launch_root * piece_offset
```

This preserves parallel offsets for multi-bore designs and avoids replacing the distinctive spearhead with an unrelated generic projectile. Exclude loading props and previous flights when gathering source meshes.

The visible release and muzzle effects must agree with the accepted shot. Client prediction may make release responsive, while the server owns shot acceptance, cadence, ammo, hit resolution, and damage. Handle rejected predictions using the existing synchronization path.

If the client renders its own predicted flight, avoid also showing that player's replicated server projectile. Give overlapping shots independent lifetimes; a new shot must not erase the previous flight. Clean up flights at impact/range and on relevant lifecycle changes.

Use ray or swept collision for fast projectiles, according to the existing game. A cosmetic projectile touching a fish is not sufficient evidence that authoritative damage works.

## Reload, switching, and lifecycle

Follow the project's existing procedural or clip-driven animation system. Keep camera sway separate from mechanism travel. For authored animations, use the project's event markers; for procedural motion, use one coherent state/timeline and an exact rest transform.

Connect ammunition, loaded-mesh visibility, carried reload props, sound, pump/slide movement, and reload completion. Reset per-cycle flags such as sound-played markers. Prevent the loaded mesh and carried replacement from appearing together accidentally.

Keep server ammo state per player and per weapon when switching is allowed. Switching away and back must not silently refill ammunition or bypass reload/cooldown rules. Define whether reload resumes, completes in the background, or cancels according to the game; keep client presentation consistent with that decision.

Validate equip requests against the game's registry and availability rules. Avoid adding a free all-weapons selector to a progression game unless requested.

## Test the actual running game

Some Studio tool environments use a separate module cache for tool-executed `require`; a fresh module instance may not represent game state. Prefer observable instances/attributes or a Studio-only bridge into the running module's public API.

For long tests, dispatch asynchronously and record results for later inspection rather than blocking a tool call on a long Bindable invocation. Debug hooks must not expose production bypasses.

Coordinate shared Studio sessions. Read tools that require Edit can interrupt Play even if they do not modify scripts. Hold incompatible operations during tests, check the current mode after interruptions, and do not stop another task's playtest without coordination.

Inspect the actual Play viewport using the available supported capture/UI tool. Some Studio capture tools only work in Edit. Do not accept a blank or stale frame as visual verification.

| Check | Evidence |
|---|---|
| Equip each weapon | Correct model, textures, orientation, hand placement; no stale previous model |
| Release | Correct projectile mesh count; origin at the intended launch frame; forward trajectory |
| Seating | Each loaded shaft is inside its intended bore/guide before firing |
| Body integrity | Body remains assembled; grip, stock, sights and mounts remain connected |
| Reload/reset | Empty and partial cycles complete; visibility, sound, moving group and ammo agree |
| Repeat cycle | Second reload works too; pump/slide returns to rest without drift |
| Switching | Ammo persists; behavior during reload follows the game's chosen rule |
| Cadence | Rapid requests do not bypass server cooldown or produce duplicate damage |
| Target hit | Actual server hit/damage result, not only particles or local intersection |
| Lifecycle | Relevant death/respawn, unequip and re-equip paths clear stale state |
| UI, if requested | Real key/button/touch entry and Equip action work; previews fit and list scrolls |
| Cleanup | No leaked flights, carried props, duplicate viewmodels or new runtime errors |

Capture short-lived flight data in the firing callback or first frame; polling seconds later can miss an otherwise valid projectile entirely. Measure pump motion relative to the body to remove camera motion from the result.

Do the checks proportionate to the changes. If a behavior is not tested, identify it as untested rather than reporting an overall pass. Fix failed checks, persist runtime experiments back to the authoritative edit source, and verify the affected path again.

Save the requested Studio changes. Publishing a live release is a separate action governed by the user's scope. Record source/export locations, import IDs, observations, and remaining limitations in the task deliverables, not in the reusable skill.
