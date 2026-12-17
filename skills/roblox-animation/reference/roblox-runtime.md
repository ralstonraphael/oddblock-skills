# The runtime layer: what to author, what to code

The most common mistake is baking runtime feel into a clip. Once camera kick or idle sway is in
an authored animation it cannot respond to state, cannot be tuned without a re-export, and
double-applies against whatever code already does it.

## The split

**Author a clip when** the motion is a *performance* with staging — body mechanics, reloads,
equip/unequip, locomotion cycles, the hand-and-weapon choreography of a shot, NPC acting.

**Write code when** the motion must respond to live state — camera recoil, idle weapon sway,
walk bob, aim offsets, look direction, carry weight, context camera shake, anything that blends
by a continuous parameter.

The seam: a firing clip authors *what the hands and weapon do*; a spring in code kicks *the
camera*. Both fire on the same frame, neither knows about the other.

If procedural motion already drives a first-person rig, inspect the separate character rig before attaching a clip. Make sure an animation visible to other players does not double the motion the camera sees.

## Markers, not timers

Never synchronise gameplay to `task.wait`. Timing changes when the clip does; a marker moves
with it.

```lua
local track = animator:LoadAnimation(anim)
track:GetMarkerReachedSignal("SpearInserted"):Connect(function()
    -- the round is mechanically in the gun at this instant
end)
track:Play()
```

Example names include `Fire` · `SpearReleased` · `ReloadStart` · `SpearRemoved` · `SpearInserted` ·
`ReloadComplete` · `Footstep` · `Splash` · `Impact`.

Put the marker on the frame the *mechanical* event happens, not where it looks nice.

## Priority

| Priority | Use |
| --- | --- |
| `Core` | idle |
| `Idle` | idle variants |
| `Movement` | walk, run, swim |
| `Action` | reload, equip, gestures |
| `Action2`–`Action4` | layered/overriding one-shots |

For a missing clip, check asset access, joint names, priority and other tracks playing on the same rig.

## Blending

- `track:Play(fadeTime)` — 0.1–0.2s for most transitions; **0** for an impulse (a faded recoil
  is a soft recoil).
- `track:Stop(fadeTime)` — longer than the fade in, usually.
- `AdjustSpeed` to retime without re-exporting, but not as a substitute for correct timing.
- Weight-blend two clips rather than authoring every combination.

## IKControl instead of clip variants

Try an `IKControl` constraint over the base animation to reach several targets with one clip.

```lua
local ik = Instance.new("IKControl")
ik.Type = Enum.IKControlType.Position
ik.EndEffector = character.LeftHand
ik.ChainRoot = character.LeftUpperArm
ik.Target = gripAttachmentPart
ik.Parent = humanoid
```

For a weapon with several grip positions, move the target attachment and bring the hand to it. Review reach on both the local avatar and another client.

## Validating an imported clip

1. Right rig, right character.
2. No flipped axes (a limb rotating the wrong way = coordinate conversion, not a keying error).
3. No scale change.
4. Duration matches Blender.
5. Loop flag correct; a one-shot set to loop is a very common accident.
6. Priority appropriate.
7. Blends cleanly in and out of neighbours.
8. First person: nothing crosses the camera's near plane.
9. Hands do not separate from the weapon.
