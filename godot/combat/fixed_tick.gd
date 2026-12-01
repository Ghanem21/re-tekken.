## Fixed-tick combat simulation constants.
##
## Authoritative match sim runs at FIXED_TICK_HZ logical Hz, independent of
## render FPS. Presentation (anim, VFX, camera) interpolates/renders freely;
## gameplay state advances only on sim ticks.
##
## Week-1 spike should lock float vs quantized policy for future netcode.
## Do not put match flow here — see MatchDirector.
class_name FixedTick
extends Object

## Logical simulation rate (Hz). Match Director and FighterController advance
## combat state at this rate via an accumulator in _physics_process or a
## dedicated sim clock.
const FIXED_TICK_HZ: int = 60

## Seconds per logical tick.
const FIXED_DELTA: float = 1.0 / float(FIXED_TICK_HZ)

## Input buffer window in logical frames (6–10 per production plan).
const INPUT_BUFFER_FRAMES: int = 8
