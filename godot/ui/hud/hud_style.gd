## HudStyle — phone-readable match HUD presentation helpers.
##
## Prefer high-contrast fills + outline text so labels survive noon OLED glare
## and busy stage backdrops (roster bible / preferences: graphics matter).
class_name HudStyle
extends RefCounted

## Phone glance floors — health / timer / round chrome must clear OLED glare.
const NAME_SIZE := 28
const NAME_OUTLINE := 9
## Quiet match fighter nameplates beside the life bars.
const MATCH_NAME_PLATE_MIN := Vector2(172, 48)
const MATCH_NAME_PLATE := Color(0.02, 0.04, 0.07, 0.86)
const MATCH_NAME_PLATE_BORDER := Color(0.92, 0.96, 1.0, 0.55)
## Shared plate-helper rim width — peer floors for match/dummy/mode/tip/list/result.
const PLATE_BORDER_WIDTH := 3
const TIMER_SIZE := 52
const TIMER_OUTLINE := 11
## Round-win pip floors — kid glanceable score under the match clock.
const ROUND_SIZE := 26
const ROUND_OUTLINE := 8
const ROUND_PLATE_MIN := Vector2(200, 48)
const ROUND_PLATE := Color(0.02, 0.04, 0.07, 0.86)
const WIN_PIP_FILLED := "●"
const WIN_PIP_EMPTY := "○"
const STAGE_SIZE := 20
const STAGE_OUTLINE := 7
## Stage-select venue tiles — tall phone targets, denser quiet name plate.
const STAGE_TILE_MIN_HEIGHT := 144.0
const STAGE_TILE_NAME_MIN := 24
const STAGE_TILE_NAME_MAX := 28
const STAGE_TILE_TAG_MIN := 18
const STAGE_TILE_TAG_MAX := 18
const STAGE_TILE_CHIP_SIZE := 16
const STAGE_TILE_PLATE := Color(0.02, 0.03, 0.05, 0.86)
const STAGE_TITLE_SIZE := 24
## Shout callout floors — ROUND START / FIGHT / KO / TIME on phones.
const BANNER_SIZE := 64
const BANNER_OUTLINE := 14
const BANNER_SCALE_PUNCH := 1.42
const BANNER_PLATE_MIN := Vector2(760, 132)
const BUTTON_SIZE := 20
## Generic match-button rim — catch up to edge-tint peers (not a soft wash).
const BUTTON_BORDER := Color(1.0, 1.0, 1.0, 0.55)
const BUTTON_BORDER_WIDTH := 3
## Life-bar floors — thicker chrome so kids can track HP on phones.
const BAR_HEIGHT := 44
const BAR_BORDER_WIDTH := 4
const BAR_CORNER := 8

const P1_FILL := Color(0.16, 0.86, 0.48, 1.0)
const P2_FILL := Color(1.0, 0.38, 0.28, 1.0)
const BAR_BG := Color(0.04, 0.05, 0.07, 0.94)
const BAR_BORDER := Color(1.0, 1.0, 1.0, 0.55)
const OUTLINE := Color(0.0, 0.0, 0.0, 0.94)
const LABEL_FG := Color(0.98, 0.98, 0.96, 1.0)
const TIMER_FG := Color(1.0, 0.95, 0.55, 1.0)
const TIMER_URGENT := Color(1.0, 0.42, 0.32, 1.0)
## Quiet match-clock wash — denser plate so kids can read digits on busy stages.
const TIMER_PLATE_MIN := Vector2(176, 104)
const TIMER_PLATE := Color(0.02, 0.04, 0.07, 0.86)
const TIMER_PLATE_URGENT := Color(0.16, 0.04, 0.04, 0.88)
const ROUND_FG := Color(0.94, 0.96, 0.98, 1.0)
const STAGE_FG := Color(0.88, 0.93, 0.96, 1.0)
const BANNER_ROUND := Color(1.0, 0.9, 0.35, 1.0)
const BANNER_FIGHT := Color(1.0, 0.99, 0.94, 1.0)
const BANNER_KO := Color(1.0, 0.28, 0.22, 1.0)
const BANNER_TIME := Color(1.0, 0.78, 0.28, 1.0)
const BANNER_WIN := Color(0.45, 0.95, 0.55, 1.0)
const BANNER_DRAW := Color(0.75, 0.85, 1.0, 1.0)
const BANNER_PLATE := Color(0.01, 0.02, 0.04, 0.86)
const BANNER_PLATE_TINT := 0.32
## Quiet life-bar wash — denser strip under names + bars on busy stages.
const HEALTH_PLATE_MIN := Vector2(0, 104)
const HEALTH_PLATE := Color(0.02, 0.03, 0.05, 0.86)
## Low-HP / danger edge floors — deepened coral cue α ≤ ~0.34, distinct from KO wash.
const DANGER_LABEL_SIZE := 30
const DANGER_LABEL_OUTLINE := 8
const DANGER_FG := Color(1.0, 0.48, 0.34, 1.0)
const DANGER_PLATE := Color(0.14, 0.03, 0.04, 0.86)
const DANGER_PLATE_MIN := Vector2(224, 48)
const DANGER_FILL := Color(1.0, 0.34, 0.28, 1.0)
const DANGER_FLASH_ALPHA := 0.32
const DANGER_FLASH_ALPHA_MAX := 0.34
const DANGER_FLASH_HOLD := 0.2
const DANGER_FLASH_DECAY := 0.18
## HP ratio at or below this reads as the danger edge on phones.
const DANGER_HP_RATIO := 0.22
## Training combo / input hint floors — one quiet plate, two glance lines.
const COMBO_HINT_SIZE := 24
const COMBO_HINT_OUTLINE := 7
const COMBO_HINT_SUB_SIZE := 22
const COMBO_HINT_SUB_OUTLINE := 7
const COMBO_HINT_FG := Color(0.94, 0.98, 0.92, 1.0)
const COMBO_HINT_SUB_FG := Color(0.78, 0.92, 0.88, 1.0)
const COMBO_HINT_PLATE_MIN := Vector2(400, 88)
const COMBO_HINT_PLATE := Color(0.02, 0.08, 0.09, 0.86)
## Training input-buffer / command-history strip — kid glanceable pad trail.
const INPUT_BUFFER_SIZE := 24
const INPUT_BUFFER_OUTLINE := 7
const INPUT_BUFFER_FG := Color(0.9, 0.96, 0.98, 1.0)
const INPUT_BUFFER_PLATE_MIN := Vector2(400, 64)
const INPUT_BUFFER_PLATE := Color(0.02, 0.05, 0.08, 0.86)
const INPUT_BUFFER_MAX_EVENTS := 6
const INPUT_BUFFER_IDLE := "INPUT · LP · RP · LK · RK"
## Training frame-data / advantage floors — kid glanceable S·A·R + HIT/BLK.
const FRAME_DATA_SIZE := 24
const FRAME_DATA_OUTLINE := 7
const FRAME_DATA_SUB_SIZE := 22
const FRAME_DATA_SUB_OUTLINE := 7
const FRAME_DATA_FG := Color(0.96, 0.98, 0.9, 1.0)
const FRAME_DATA_SUB_FG := Color(0.88, 0.95, 0.78, 1.0)
const FRAME_DATA_PLATE_MIN := Vector2(400, 96)
const FRAME_DATA_PLATE := Color(0.03, 0.06, 0.04, 0.86)
const FRAME_DATA_IDLE := "FRAMES · pick a move"
const FRAME_DATA_ADV_IDLE := "HIT / BLK after connect"
## Match combo-counter floors — deepened HIT count + soft amber flash α ≤ ~0.34.
const COMBO_COUNT_SIZE := 40
const COMBO_COUNT_OUTLINE := 10
const COMBO_COUNT_FG := Color(1.0, 0.94, 0.48, 1.0)
const COMBO_COUNT_PLATE_MIN := Vector2(248, 72)
const COMBO_COUNT_PLATE := Color(0.04, 0.05, 0.02, 0.88)
## Soft amber hit-count flash — phone glance without wash.
const COMBO_COUNT_FLASH_ALPHA := 0.32
const COMBO_COUNT_FLASH_ALPHA_MAX := 0.34
const COMBO_COUNT_FLASH_HOLD := 0.2
const COMBO_COUNT_FLASH_DECAY := 0.18
## Show the counter once a true multi-hit string is underway.
const COMBO_COUNT_SHOW_MIN := 2
## Match-end results — large type + plates, one CTA group, no clutter.
const RESULT_TITLE_SIZE := 52
const RESULT_TITLE_OUTLINE := 11
const RESULT_SCORE_SIZE := 28
const RESULT_HINT_SIZE := 20
const RESULT_HINT_OUTLINE := 7
## Quiet win-quote nameplate under P1/P2 WINS — kid glanceable on phones.
const RESULT_NAME_SIZE := 28
const RESULT_NAME_OUTLINE := 7
const RESULT_QUOTE_SIZE := 22
const RESULT_QUOTE_OUTLINE := 7
const RESULT_NAME_PLATE_MIN := Vector2(0, 96)
const RESULT_NAME_FG := Color(0.98, 0.98, 0.96, 1.0)
const RESULT_QUOTE_FG := Color(0.9, 0.95, 0.98, 1.0)
const RESULT_NAME_PLATE := Color(0.03, 0.06, 0.1, 0.86)
const RESULT_NAME_PLATE_BORDER := Color(0.95, 0.88, 0.4, 0.55)
## Match pause CTA floors (340×88 / 340×80) so rematch/quit feel identical on phones.
const REMATCH_MIN := Vector2(340, 88)
const QUIT_MIN := Vector2(340, 80)
const REMATCH_FONT := 32
const QUIT_FONT := 28
const REMATCH_OUTLINE := 7
const REMATCH_CAPTION := "REMATCH"
const CONTINUE_CAPTION := "CONTINUE"
const RESULTS_SCRIM := Color(0.01, 0.02, 0.05, 0.86)
const RESULTS_PLATE := Color(0.04, 0.06, 0.1, 0.92)
const RESULTS_PLATE_BORDER := Color(0.95, 0.88, 0.4, 0.55)
## Quiet wash behind rematch/continue + quit so CTAs clear busy stages.
const RESULTS_CTA_PLATE_MIN := Vector2(400, 260)
const RESULTS_CTA_PLATE := Color(0.02, 0.04, 0.07, 0.86)
const REMATCH_FILL := Color(0.92, 0.74, 0.22, 0.96)
const REMATCH_BORDER := Color(1.0, 0.95, 0.7, 0.95)
const REMATCH_TEXT := Color(0.08, 0.09, 0.1, 1.0)
const QUIT_FILL := Color(0.12, 0.16, 0.22, 0.94)
const QUIT_BORDER := Color(0.85, 0.9, 0.96, 0.55)
const QUIT_TEXT := Color(0.96, 0.97, 0.98, 1.0)
## Character-select grid floors — oversized tiles/labels, clearer focus, no clutter.
const SELECT_CELL_MIN := Vector2(148, 176)
const SELECT_SIDE_MIN := Vector2(240, 300)
const SELECT_NAME_MIN := 20
const SELECT_NAME_MAX := 26
const SELECT_SIDE_NAME_SIZE := 32
const SELECT_SIDE_NAME_OUTLINE := 8
const SELECT_BIO_SIZE := 22
const SELECT_BIO_OUTLINE := 7
const SELECT_FOCUS_BORDER := 5
const SELECT_GRID_SEP := 10
const SELECT_FOCUS_HALO := 3.2
## Quiet name/bio plate wash — denser over silhouettes, not a card.
const SELECT_NAME_PLATE := Color(0.02, 0.04, 0.07, 0.86)
const SELECT_NAME_PLATE_EDGE := Color(0.55, 0.85, 0.9, 0.55)
const SELECT_BIO_FG := Color(0.88, 0.95, 0.98, 1.0)
## Versus/training setup floors — P1/P2 ready flow, large prompt + CTA.
## Versus / training setup floors — oversized pick prompt + quiet FIGHT CTA.
const SETUP_PROMPT_SIZE := 28
const SETUP_PROMPT_OUTLINE := 8
const SETUP_META_SIZE := 20
const SETUP_META_OUTLINE := 7
const SETUP_BADGE_SIZE := 20
const SETUP_CTA_MIN := Vector2(300, 84)
const SETUP_CTA_FONT := 32
const SETUP_CTA_OUTLINE := 7
const SETUP_READY_FG := Color(1.0, 0.94, 0.55, 1.0)
const SETUP_PICK_FG := Color(0.96, 0.98, 1.0, 1.0)
const SETUP_META_READY := Color(0.55, 0.95, 0.7, 1.0)
const SETUP_META_PICK := Color(1.0, 0.88, 0.4, 1.0)
const SETUP_CTA_PLATE := Color(0.02, 0.05, 0.08, 0.86)
## Main-flow mode tiles — oversized phone targets, clear FIGHT / TRAINING / OPTIONS.
const MODE_TILE_MIN := Vector2(0, 104)
const MODE_TILE_FONT := 36
const MODE_TILE_OUTLINE := 7
## OPTIONS / mode tip floors — denser kid glance strip under mode tiles (quiet wash).
const MODE_HINT_SIZE := 26
const MODE_HINT_OUTLINE := 8
const MODE_HINT_PLATE_MIN := Vector2(0, 80)
const MODE_FIGHT_FILL := Color(0.95, 0.78, 0.28, 1.0)
const MODE_TRAIN_FILL := Color(0.35, 0.78, 0.82, 1.0)
const MODE_OPTIONS_FILL := Color(0.55, 0.62, 0.72, 1.0)
const MODE_FIGHT_TEXT := Color(0.08, 0.1, 0.12, 1.0)
const MODE_TRAIN_TEXT := Color(0.04, 0.1, 0.12, 1.0)
const MODE_OPTIONS_TEXT := Color(0.96, 0.98, 1.0, 1.0)
const MODE_HINT_FG := Color(0.96, 0.98, 1.0, 1.0)
const MODE_HINT_PLATE := Color(0.02, 0.05, 0.09, 0.88)
const MODE_HINT_PLATE_BORDER := Color(0.62, 0.84, 0.92, 0.55)
const MODE_HINT_PULSE := 0.18
## Match loading / ROUND START tip floors — denser kid glance strip under the shout.
const LOAD_TIP_SIZE := 26
const LOAD_TIP_OUTLINE := 8
const LOAD_TIP_PLATE_MIN := Vector2(0, 80)
const LOAD_TIP_FG := Color(0.94, 0.97, 0.99, 1.0)
const LOAD_TIP_PLATE := Color(0.03, 0.06, 0.1, 0.86)
const LOAD_TIP_PLATE_BORDER := Color(0.55, 0.78, 0.86, 0.55)
## Pause command / move list floors — denser quiet plate, kid pad captions.
const MOVE_LIST_TITLE_SIZE := 24
const MOVE_LIST_TITLE_OUTLINE := 7
const MOVE_LIST_ROW_SIZE := 22
const MOVE_LIST_ROW_OUTLINE := 7
const MOVE_LIST_PLATE_MIN := Vector2(0, 188)
const MOVE_LIST_TITLE_FG := Color(0.98, 0.92, 0.55, 1.0)
const MOVE_LIST_ROW_FG := Color(0.94, 0.97, 0.99, 1.0)
const MOVE_LIST_PLATE := Color(0.03, 0.06, 0.1, 0.86)
const MOVE_LIST_PLATE_BORDER := Color(0.55, 0.78, 0.86, 0.55)
## Block / stun HUD cue floors — deepened ice BLOCK + amber STUN peers, no glow spam.
const STUN_LABEL_SIZE := 30
const STUN_LABEL_OUTLINE := 8
const BLOCK_LABEL_SIZE := 30
const BLOCK_LABEL_OUTLINE := 8
const STUN_FG := Color(1.0, 0.82, 0.35, 1.0)
const BLOCK_FG := Color(0.7, 0.92, 1.0, 1.0)
const STUN_PLATE := Color(0.12, 0.06, 0.02, 0.86)
const BLOCK_PLATE := Color(0.04, 0.12, 0.18, 0.86)
const STUN_PLATE_MIN := Vector2(224, 48)
const BLOCK_PLATE_MIN := Vector2(224, 48)
const STUN_FLASH_ALPHA := 0.32
const BLOCK_FLASH_ALPHA := 0.32
const BLOCK_FLASH_DECAY := 0.18
const HIT_FLASH_ALPHA_MIN := 0.32
const HIT_FLASH_ALPHA_MAX := 0.34
## Perfect / just-guard floors — deepened ice-white cue α ≤ ~0.34, distinct from BLOCK, no wash.
const PERFECT_LABEL_SIZE := 30
const PERFECT_LABEL_OUTLINE := 8
const PERFECT_FG := Color(0.92, 1.0, 1.0, 1.0)
const PERFECT_PLATE := Color(0.03, 0.12, 0.16, 0.86)
const PERFECT_PLATE_MIN := Vector2(224, 48)
const PERFECT_FLASH_ALPHA := 0.32
const PERFECT_FLASH_ALPHA_MAX := 0.34
const PERFECT_FLASH_HOLD := 0.2
const PERFECT_FLASH_DECAY := 0.18
## Mirror FighterController.PERFECT_BLOCK_FRAMES for smoke / docs.
const PERFECT_BLOCK_FRAMES := 6
## Impact freeze / hitstop flash floors — deepened soft α ≤ ~0.34, no wash.
const FREEZE_FLASH_ALPHA_MIN := 0.32
const FREEZE_FLASH_ALPHA_MAX := 0.34
const FREEZE_FLASH_FOV_MAX := 4.0
const FREEZE_FLASH_HOLD := 0.2
const FREEZE_FLASH_DECAY := 0.18
## KO / round-end flash floors — soft α ≤ ~0.34, distinct KO vs TIME, no wash.
const KO_FLASH_ALPHA := 0.32
const TIME_FLASH_ALPHA := 0.32
const ROUND_END_FLASH_ALPHA_MAX := 0.34
const ROUND_END_FLASH_HOLD := 0.34
const ROUND_END_FLASH_DECAY := 0.18
## Throw / grab telegraph floors — deepened rose cue α ≤ ~0.34, distinct from BREAK, no wash.
const THROW_LABEL_SIZE := 30
const THROW_LABEL_OUTLINE := 8
const THROW_FG := Color(0.98, 0.58, 0.76, 1.0)
const THROW_PLATE := Color(0.14, 0.04, 0.1, 0.86)
const THROW_PLATE_MIN := Vector2(224, 48)
const THROW_FLASH_ALPHA := 0.32
const THROW_FLASH_ALPHA_MAX := 0.34
const THROW_FLASH_HOLD := 0.2
const THROW_FLASH_DECAY := 0.18
## Throw-break / throw-tech floors — deepened mint cue α ≤ ~0.34, distinct from THROW, no wash.
const THROW_BREAK_LABEL_SIZE := 30
const THROW_BREAK_LABEL_OUTLINE := 8
const THROW_BREAK_FG := Color(0.55, 1.0, 0.88, 1.0)
const THROW_BREAK_PLATE := Color(0.02, 0.14, 0.12, 0.86)
const THROW_BREAK_PLATE_MIN := Vector2(224, 48)
const THROW_BREAK_FLASH_ALPHA := 0.32
const THROW_BREAK_FLASH_ALPHA_MAX := 0.34
const THROW_BREAK_FLASH_HOLD := 0.2
const THROW_BREAK_FLASH_DECAY := 0.18
## Counter-hit flash floors — deepened lime cue α ≤ ~0.34, distinct from HIT/BLOCK, no wash.
const COUNTER_LABEL_SIZE := 30
const COUNTER_LABEL_OUTLINE := 8
const COUNTER_FG := Color(0.68, 1.0, 0.52, 1.0)
const COUNTER_PLATE := Color(0.04, 0.12, 0.05, 0.86)
const COUNTER_PLATE_MIN := Vector2(224, 48)
const COUNTER_FLASH_ALPHA := 0.32
const COUNTER_FLASH_ALPHA_MAX := 0.34
const COUNTER_FLASH_HOLD := 0.2
const COUNTER_FLASH_DECAY := 0.18
## Launcher / launch flash floors — deepened violet cue α ≤ ~0.34, distinct from AIR/HIT, no wash.
const LAUNCH_LABEL_SIZE := 30
const LAUNCH_LABEL_OUTLINE := 8
const LAUNCH_FG := Color(0.9, 0.7, 1.0, 1.0)
const LAUNCH_PLATE := Color(0.1, 0.03, 0.16, 0.86)
const LAUNCH_PLATE_MIN := Vector2(224, 48)
const LAUNCH_FLASH_ALPHA := 0.32
const LAUNCH_FLASH_ALPHA_MAX := 0.34
const LAUNCH_FLASH_HOLD := 0.2
const LAUNCH_FLASH_DECAY := 0.18
## Wall bounce / splat floors — deepened dusty flash α ≤ ~0.34, no wash.
const WALL_LABEL_SIZE := 30
const WALL_LABEL_OUTLINE := 8
const WALL_FG := Color(0.98, 0.9, 0.58, 1.0)
const WALL_PLATE := Color(0.1, 0.07, 0.03, 0.86)
const WALL_PLATE_MIN := Vector2(224, 48)
const WALL_FLASH_ALPHA := 0.32
const WALL_FLASH_ALPHA_MAX := 0.34
const WALL_FLASH_HOLD := 0.2
const WALL_FLASH_DECAY := 0.18
## Graybox walls sit at ±12; trigger cue near the contact band.
const WALL_EDGE_X := 11.15
## Juggle / airborne height floors — deepened sky flash α ≤ ~0.34, no wash.
const JUGGLE_LABEL_SIZE := 30
const JUGGLE_LABEL_OUTLINE := 8
const JUGGLE_FG := Color(0.7, 0.92, 1.0, 1.0)
const JUGGLE_PLATE := Color(0.03, 0.1, 0.16, 0.86)
const JUGGLE_PLATE_MIN := Vector2(224, 48)
const JUGGLE_FLASH_ALPHA := 0.32
const JUGGLE_FLASH_ALPHA_MAX := 0.34
const JUGGLE_FLASH_HOLD := 0.2
const JUGGLE_FLASH_DECAY := 0.18
## Feet height band where airborne juggle reads on phone fight-cam.
const JUGGLE_HEIGHT_Y := 0.65
## Wakeup / getup floors — deepened amber cue α ≤ ~0.34, distinct from WALL/STUN, no wash.
const WAKE_LABEL_SIZE := 30
const WAKE_LABEL_OUTLINE := 8
const WAKE_FG := Color(0.98, 0.84, 0.55, 1.0)
const WAKE_PLATE := Color(0.12, 0.08, 0.03, 0.86)
const WAKE_PLATE_MIN := Vector2(224, 48)
const WAKE_FLASH_ALPHA := 0.32
const WAKE_FLASH_ALPHA_MAX := 0.34
const WAKE_FLASH_HOLD := 0.2
const WAKE_FLASH_DECAY := 0.18
## Sidestep / dash trail floors — deepened mint cue α ≤ ~0.34, distinct from AIR/WAKE, no wash.
const SIDE_LABEL_SIZE := 30
const SIDE_LABEL_OUTLINE := 8
const SIDE_FG := Color(0.55, 0.95, 0.78, 1.0)
const SIDE_PLATE := Color(0.03, 0.1, 0.08, 0.86)
const SIDE_PLATE_MIN := Vector2(224, 48)
const SIDE_FLASH_ALPHA := 0.32
const SIDE_FLASH_ALPHA_MAX := 0.34
const SIDE_TRAIL_ALPHA := 0.32
const SIDE_TRAIL_ALPHA_MAX := 0.34
const SIDE_FLASH_HOLD := 0.2
const SIDE_FLASH_DECAY := 0.18
const SIDE_TRAIL_HOLD := 0.22
## Crouch / duck floors — deepened steel cue α ≤ ~0.34, distinct from SIDE/BLOCK, no wash.
const CROUCH_LABEL_SIZE := 30
const CROUCH_LABEL_OUTLINE := 8
const CROUCH_FG := Color(0.72, 0.84, 0.98, 1.0)
const CROUCH_PLATE := Color(0.04, 0.07, 0.12, 0.86)
const CROUCH_PLATE_MIN := Vector2(224, 48)
const CROUCH_FLASH_ALPHA := 0.32
const CROUCH_FLASH_ALPHA_MAX := 0.34
const CROUCH_FLASH_HOLD := 0.2
const CROUCH_FLASH_DECAY := 0.18
## Jump / hop floors — deepened violet cue α ≤ ~0.34, distinct from AIR/SIDE/DUCK, no wash.
const JUMP_LABEL_SIZE := 30
const JUMP_LABEL_OUTLINE := 8
const JUMP_FG := Color(0.78, 0.68, 1.0, 1.0)
const JUMP_PLATE := Color(0.08, 0.04, 0.14, 0.86)
const JUMP_PLATE_MIN := Vector2(224, 48)
const JUMP_FLASH_ALPHA := 0.32
const JUMP_FLASH_ALPHA_MAX := 0.34
const JUMP_FLASH_HOLD := 0.2
const JUMP_FLASH_DECAY := 0.18
## Knockdown floors — deepened rose DOWN cue α ≤ ~0.34, distinct from WALL/WAKE/JUMP, no wash.
const KD_LABEL_SIZE := 30
const KD_LABEL_OUTLINE := 8
const KD_FG := Color(0.98, 0.7, 0.62, 1.0)
const KD_PLATE := Color(0.12, 0.04, 0.05, 0.86)
const KD_PLATE_MIN := Vector2(224, 48)
const KD_FLASH_ALPHA := 0.32
const KD_FLASH_ALPHA_MAX := 0.34
const KD_FLASH_HOLD := 0.2
const KD_FLASH_DECAY := 0.18
## Damage popup floors — large outlined HIT vs ice BLOCK, no glow spam.
const DAMAGE_HIT_SIZE := 40
const DAMAGE_HIT_OUTLINE := 8
const DAMAGE_BLOCK_SIZE := 30
const DAMAGE_BLOCK_OUTLINE := 8
const DAMAGE_HIT_FG := Color(1.0, 0.9, 0.32, 1.0)
const DAMAGE_BLOCK_FG := Color(0.68, 0.9, 1.0, 1.0)
const DAMAGE_POP_MIN := Vector2(148, 48)
## Training HUD dummy chrome — quiet state plate + large cycle CTA, no clutter.
const DUMMY_CTA_MIN := Vector2(260, 80)
const DUMMY_CTA_FONT := 22
const DUMMY_CTA_OUTLINE := 7
const DUMMY_FILL := Color(0.12, 0.38, 0.44, 0.94)
const DUMMY_BORDER := Color(0.45, 0.9, 0.92, 0.7)
const DUMMY_TEXT := Color(0.95, 0.99, 0.98, 1.0)
const DUMMY_PLATE_MIN := Vector2(280, 188)
const DUMMY_PLATE := Color(0.02, 0.1, 0.12, 0.86)
## Kid-readable practice dummy STATE strip — mode name + short status.
const DUMMY_STATE_SIZE := 26
const DUMMY_STATE_OUTLINE := 8
const DUMMY_STATE_SUB_SIZE := 22
const DUMMY_STATE_SUB_OUTLINE := 7
const DUMMY_STATE_PLATE_MIN := Vector2(260, 80)
const DUMMY_STATE_FG := Color(0.95, 0.99, 0.98, 1.0)
const DUMMY_STATE_SUB_FG := Color(0.78, 0.94, 0.92, 1.0)
const DUMMY_STATE_PLATE := Color(0.03, 0.1, 0.12, 0.86)
const DUMMY_STATE_PLATE_BORDER := Color(0.45, 0.9, 0.92, 0.55)
const TRAIN_ROUND_FG := Color(0.55, 0.95, 0.9, 1.0)
## Pause menu CTA floors — oversized RESUME / QUIT, quiet scrim, no clutter.
const PAUSE_RESUME_MIN := Vector2(340, 88)
const PAUSE_QUIT_MIN := Vector2(340, 80)
const PAUSE_RESUME_FONT := 32
const PAUSE_QUIT_FONT := 28
const PAUSE_CTA_OUTLINE := 7
const PAUSE_SCRIM := Color(0.01, 0.02, 0.05, 0.86)
const PAUSE_RESUME_FILL := Color(0.92, 0.74, 0.22, 0.96)
const PAUSE_RESUME_BORDER := Color(1.0, 0.95, 0.7, 0.95)
const PAUSE_RESUME_TEXT := Color(0.08, 0.09, 0.1, 1.0)
const PAUSE_QUIT_FILL := Color(0.12, 0.16, 0.22, 0.94)
const PAUSE_QUIT_BORDER := Color(0.85, 0.9, 0.96, 0.55)
const PAUSE_QUIT_TEXT := Color(0.96, 0.97, 0.98, 1.0)


static func apply_outlined_label(label: Label, size: int, fg: Color = LABEL_FG, outline: int = 6) -> void:
	if label == null:
		return
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", fg)
	label.add_theme_color_override("font_outline_color", OUTLINE)
	label.add_theme_constant_override("outline_size", outline)


static func banner_color(kind: StringName) -> Color:
	match kind:
		&"fight":
			return BANNER_FIGHT
		&"ko":
			return BANNER_KO
		&"time":
			return BANNER_TIME
		&"win":
			return BANNER_WIN
		&"draw":
			return BANNER_DRAW
		_:
			return BANNER_ROUND


static func banner_plate_color(kind: StringName = &"round") -> Color:
	## Kind-tinted quiet wash under the shout — one plate, no extra widgets.
	var base := BANNER_PLATE
	var tint := banner_color(kind)
	var mix := BANNER_PLATE_TINT
	return Color(
		lerpf(base.r, tint.r, mix),
		lerpf(base.g, tint.g, mix),
		lerpf(base.b, tint.b, mix),
		base.a
	)


static func apply_banner(label: Label, kind: StringName = &"round") -> void:
	## Kid phone shout — oversized outlined ROUND START / FIGHT / KO / TIME.
	apply_outlined_label(label, BANNER_SIZE, banner_color(kind), BANNER_OUTLINE)


static func apply_banner_plate(plate: ColorRect, kind: StringName = &"round") -> void:
	## Quiet banner wash — taller phone strip so the shout clears stage clutter.
	if plate == null:
		return
	plate.custom_minimum_size = BANNER_PLATE_MIN
	plate.color = banner_plate_color(kind)
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_name_label(label: Label) -> void:
	## Kid-readable fighter names on the match HUD strip.
	apply_outlined_label(label, NAME_SIZE, LABEL_FG, NAME_OUTLINE)


static func apply_match_name_plate(panel: PanelContainer) -> void:
	## Quiet wash under P1/P2 names — denser plate so labels clear busy stages.
	if panel == null:
		return
	panel.visible = true
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.custom_minimum_size = MATCH_NAME_PLATE_MIN
	var box := StyleBoxFlat.new()
	box.bg_color = MATCH_NAME_PLATE
	box.border_color = MATCH_NAME_PLATE_BORDER
	box.set_border_width_all(PLATE_BORDER_WIDTH)
	box.set_corner_radius_all(8)
	box.set_content_margin_all(8)
	panel.add_theme_stylebox_override("panel", box)


static func apply_timer_label(label: Label, urgent: bool = false) -> void:
	var fg := TIMER_URGENT if urgent else TIMER_FG
	apply_outlined_label(label, TIMER_SIZE, fg, TIMER_OUTLINE)


static func apply_round_label(label: Label) -> void:
	## Kid-readable round-win pips under the match clock.
	apply_outlined_label(label, ROUND_SIZE, ROUND_FG, ROUND_OUTLINE)


static func apply_round_plate(plate: ColorRect) -> void:
	## Quiet wash under round-win pips so the score clears busy stages.
	if plate == null:
		return
	plate.custom_minimum_size = ROUND_PLATE_MIN
	plate.color = ROUND_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func format_win_pips(wins: int, needed: int = 2) -> String:
	## Compact ●/○ pip row — filled count = round wins, empty = remaining.
	var count := maxi(needed, 1)
	var filled := clampi(wins, 0, count)
	var parts: PackedStringArray = []
	for i in count:
		parts.append(WIN_PIP_FILLED if i < filled else WIN_PIP_EMPTY)
	return " ".join(parts)


static func apply_health_plate(plate: ColorRect) -> void:
	## Quiet life-bar wash — taller phone strip under the HP chrome.
	if plate == null:
		return
	plate.custom_minimum_size = HEALTH_PLATE_MIN
	plate.color = HEALTH_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func is_danger_hp(current: float, maximum: float) -> bool:
	## Presentation helper — low-HP edge for kid glanceability on phones.
	if maximum <= 0.0:
		return false
	return current > 0.0 and (current / maximum) <= DANGER_HP_RATIO


static func apply_danger_plate(plate: ColorRect) -> void:
	## Deepened DANGER plate — low-HP edge cue for kids on phone, no glow.
	if plate == null:
		return
	plate.custom_minimum_size = DANGER_PLATE_MIN
	plate.color = DANGER_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_danger_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, DANGER_LABEL_SIZE, DANGER_FG, DANGER_LABEL_OUTLINE)


static func apply_timer_plate(plate: ColorRect, urgent: bool = false) -> void:
	## Quiet match-clock wash — denser fill + optional urgency tint under 10s.
	if plate == null:
		return
	plate.custom_minimum_size = TIMER_PLATE_MIN
	plate.color = TIMER_PLATE_URGENT if urgent else TIMER_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_combo_hint_plate(plate: ColorRect) -> void:
	## Quiet wash under training combo hint — denser fill for phone stages.
	if plate == null:
		return
	plate.custom_minimum_size = COMBO_HINT_PLATE_MIN
	plate.color = COMBO_HINT_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE


static func apply_combo_hint(label: Label) -> void:
	apply_outlined_label(label, COMBO_HINT_SIZE, COMBO_HINT_FG, COMBO_HINT_OUTLINE)


static func apply_combo_hint_sub(label: Label) -> void:
	apply_outlined_label(label, COMBO_HINT_SUB_SIZE, COMBO_HINT_SUB_FG, COMBO_HINT_SUB_OUTLINE)


static func apply_input_buffer_plate(plate: ColorRect) -> void:
	## Quiet wash under the training command-history strip.
	if plate == null:
		return
	plate.custom_minimum_size = INPUT_BUFFER_PLATE_MIN
	plate.color = INPUT_BUFFER_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_input_buffer_label(label: Label) -> void:
	## Kid-readable LP/RP trail — no arrow-glyph clutter.
	apply_outlined_label(label, INPUT_BUFFER_SIZE, INPUT_BUFFER_FG, INPUT_BUFFER_OUTLINE)


static func input_edge_labels(prev: Dictionary, curr: Dictionary) -> PackedStringArray:
	## Rising edges only — pad captions match ComboHint / training tips.
	var out: PackedStringArray = []
	var prev_h := float(prev.get("horizontal", 0.0))
	var curr_h := float(curr.get("horizontal", 0.0))
	if curr_h > 0.45 and prev_h <= 0.45:
		out.append("Forward")
	elif curr_h < -0.45 and prev_h >= -0.45:
		out.append("Back")
	if bool(curr.get("down", false)) and not bool(prev.get("down", false)):
		out.append("Down")
	if bool(curr.get("up", false)) and not bool(prev.get("up", false)):
		out.append("Up")
	_append_input_edge(out, prev, curr, "lp", "LP")
	_append_input_edge(out, prev, curr, "rp", "RP")
	_append_input_edge(out, prev, curr, "lk", "LK")
	_append_input_edge(out, prev, curr, "rk", "RK")
	_append_input_edge(out, prev, curr, "block", "BLOCK")
	_append_input_edge(out, prev, curr, "dash", "DASH")
	return out


static func _append_input_edge(
	out: PackedStringArray,
	prev: Dictionary,
	curr: Dictionary,
	key: String,
	caption: String
) -> void:
	if bool(curr.get(key, false)) and not bool(prev.get(key, false)):
		out.append(caption)


static func format_input_buffer_line(events: PackedStringArray) -> String:
	## Compact recent command trail for the training strip.
	if events.is_empty():
		return INPUT_BUFFER_IDLE
	var clipped: PackedStringArray = events.duplicate()
	while clipped.size() > INPUT_BUFFER_MAX_EVENTS:
		clipped.remove_at(0)
	return " · ".join(clipped)


static func apply_frame_data_plate(plate: ColorRect) -> void:
	## Quiet wash under the training frame-data / advantage strip.
	if plate == null:
		return
	plate.custom_minimum_size = FRAME_DATA_PLATE_MIN
	plate.color = FRAME_DATA_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_frame_data_label(label: Label) -> void:
	## Kid-readable S·A·R line — phone glance, no dense spreadsheet.
	apply_outlined_label(label, FRAME_DATA_SIZE, FRAME_DATA_FG, FRAME_DATA_OUTLINE)


static func apply_frame_data_sub(label: Label) -> void:
	## HIT/BLK advantage subline under the frame strip.
	apply_outlined_label(label, FRAME_DATA_SUB_SIZE, FRAME_DATA_SUB_FG, FRAME_DATA_SUB_OUTLINE)


static func format_signed_frames(frames: int) -> String:
	## Plus/minus frame advantage for kids — ASCII + / - only.
	if frames > 0:
		return "+%d" % frames
	if frames < 0:
		return "%d" % frames
	return "0"


static func format_frame_data_primary(move: MoveDef) -> String:
	## Startup · Active · Recovery for the current training move.
	if move == null:
		return FRAME_DATA_IDLE
	return "S%d · A%d · R%d" % [move.startup, move.active, move.recovery]


static func format_frame_data_advantage(move: MoveDef) -> String:
	## Data-card HIT/BLK advantage (stun − recovery) — kid glanceable.
	if move == null:
		return FRAME_DATA_ADV_IDLE
	var on_hit := move.hitstun - move.recovery
	var on_blk := move.blockstun - move.recovery
	return "HIT %s · BLK %s" % [format_signed_frames(on_hit), format_signed_frames(on_blk)]


static func format_live_frame_advantage(frames: int, blocked: bool) -> String:
	## Last connect readout after a training hit/block.
	var tag := "BLK" if blocked else "HIT"
	return "LAST %s %s" % [format_signed_frames(frames), tag]


static func apply_combo_count_plate(plate: ColorRect) -> void:
	## Quiet wash under the match combo counter — denser so HIT counts clear stages.
	if plate == null:
		return
	plate.custom_minimum_size = COMBO_COUNT_PLATE_MIN
	plate.color = COMBO_COUNT_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_combo_count_label(label: Label) -> void:
	## Kid-readable combo hit count — deepened outlined amber on phones.
	apply_outlined_label(label, COMBO_COUNT_SIZE, COMBO_COUNT_FG, COMBO_COUNT_OUTLINE)


static func combo_count_flash_alpha() -> float:
	## Soft amber flash strength for HIT-count ticks — capped so stages stay readable.
	return minf(COMBO_COUNT_FLASH_ALPHA, COMBO_COUNT_FLASH_ALPHA_MAX)


static func format_combo_count(hits: int) -> String:
	## Compact HIT / HITS line — show only once a string is underway.
	if hits < COMBO_COUNT_SHOW_MIN:
		return ""
	if hits == 1:
		return "1 HIT"
	return "%d HITS" % hits


static func apply_select_side_name(label: Label) -> void:
	## Oversized fighter name under the side portrait — kid glanceable on phones.
	apply_outlined_label(label, SELECT_SIDE_NAME_SIZE, LABEL_FG, SELECT_SIDE_NAME_OUTLINE)


static func apply_select_bio(label: Label, ready: bool = false, picking: bool = false) -> void:
	## Codename / READY line under the name — denser quiet bio strip, no cards.
	if label == null:
		return
	var fg := SELECT_BIO_FG
	if ready:
		fg = SETUP_META_READY
	elif picking:
		fg = SETUP_META_PICK
	apply_outlined_label(label, SELECT_BIO_SIZE, fg, SELECT_BIO_OUTLINE)


static func apply_select_name_plate(plate: ColorRect) -> void:
	## Quiet nameplate wash — denser α, no card chrome.
	if plate == null:
		return
	plate.color = SELECT_NAME_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE


static func apply_stun_plate(plate: ColorRect, blocked: bool) -> void:
	## Deepened BLOCK ice / STUN amber plates — peer floors for phone glance.
	if plate == null:
		return
	if blocked:
		plate.custom_minimum_size = BLOCK_PLATE_MIN
		plate.color = BLOCK_PLATE
	else:
		plate.custom_minimum_size = STUN_PLATE_MIN
		plate.color = STUN_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_stun_label(label: Label, blocked: bool) -> void:
	if blocked:
		apply_outlined_label(label, BLOCK_LABEL_SIZE, BLOCK_FG, BLOCK_LABEL_OUTLINE)
	else:
		apply_outlined_label(label, STUN_LABEL_SIZE, STUN_FG, STUN_LABEL_OUTLINE)


static func apply_perfect_plate(plate: ColorRect) -> void:
	## Deepened PERFECT plate — early just-guard cue for kids on phone, no glow.
	if plate == null:
		return
	plate.custom_minimum_size = PERFECT_PLATE_MIN
	plate.color = PERFECT_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_perfect_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, PERFECT_LABEL_SIZE, PERFECT_FG, PERFECT_LABEL_OUTLINE)


static func apply_throw_plate(plate: ColorRect) -> void:
	## Deepened THROW plate — grab telegraph for kids on phone, no glow.
	if plate == null:
		return
	plate.custom_minimum_size = THROW_PLATE_MIN
	plate.color = THROW_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_throw_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, THROW_LABEL_SIZE, THROW_FG, THROW_LABEL_OUTLINE)


static func apply_throw_break_plate(plate: ColorRect) -> void:
	## Deepened BREAK plate — mutual throw-tech cue for kids on phone, no glow.
	if plate == null:
		return
	plate.custom_minimum_size = THROW_BREAK_PLATE_MIN
	plate.color = THROW_BREAK_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_throw_break_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, THROW_BREAK_LABEL_SIZE, THROW_BREAK_FG, THROW_BREAK_LABEL_OUTLINE)


static func apply_counter_plate(plate: ColorRect) -> void:
	## Deepened COUNTER plate — kid-readable lime cue, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = COUNTER_PLATE_MIN
	plate.color = COUNTER_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_counter_label(label: Label) -> void:
	## Deepened outlined lime COUNTER — phone glance beyond first-pass floors.
	if label == null:
		return
	apply_outlined_label(label, COUNTER_LABEL_SIZE, COUNTER_FG, COUNTER_LABEL_OUTLINE)


static func apply_launch_plate(plate: ColorRect) -> void:
	## Deepened LAUNCH plate — kid-readable lift cue, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = LAUNCH_PLATE_MIN
	plate.color = LAUNCH_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_launch_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, LAUNCH_LABEL_SIZE, LAUNCH_FG, LAUNCH_LABEL_OUTLINE)


static func apply_wall_plate(plate: ColorRect) -> void:
	## Deepened WALL splat plate — kid-readable dusty cue, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = WALL_PLATE_MIN
	plate.color = WALL_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_wall_label(label: Label) -> void:
	## Deepened outlined dusty WALL — phone glance beyond first-pass floors.
	if label == null:
		return
	apply_outlined_label(label, WALL_LABEL_SIZE, WALL_FG, WALL_LABEL_OUTLINE)


static func near_wall_edge(world_x: float) -> bool:
	## Presentation helper — graybox WallL/WallR contact band.
	return absf(world_x) >= WALL_EDGE_X


static func apply_juggle_plate(plate: ColorRect) -> void:
	## Deepened AIR height plate — glanceable juggle cue, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = JUGGLE_PLATE_MIN
	plate.color = JUGGLE_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_juggle_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, JUGGLE_LABEL_SIZE, JUGGLE_FG, JUGGLE_LABEL_OUTLINE)


static func is_juggle_height(world_y: float) -> bool:
	## Presentation helper — airborne enough to read as a juggle on phones.
	return world_y >= JUGGLE_HEIGHT_Y


static func apply_wake_plate(plate: ColorRect) -> void:
	## Deepened WAKE plate — getup cue for kids on phone, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = WAKE_PLATE_MIN
	plate.color = WAKE_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_wake_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, WAKE_LABEL_SIZE, WAKE_FG, WAKE_LABEL_OUTLINE)


static func apply_side_plate(plate: ColorRect) -> void:
	## Deepened SIDE plate — dash / lateral-dodge cue for kids on phone, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = SIDE_PLATE_MIN
	plate.color = SIDE_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_side_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, SIDE_LABEL_SIZE, SIDE_FG, SIDE_LABEL_OUTLINE)


static func apply_crouch_plate(plate: ColorRect) -> void:
	## Deepened DUCK plate — crouch cue for kids on phone, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = CROUCH_PLATE_MIN
	plate.color = CROUCH_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_crouch_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, CROUCH_LABEL_SIZE, CROUCH_FG, CROUCH_LABEL_OUTLINE)


static func apply_jump_plate(plate: ColorRect) -> void:
	## Deepened JUMP plate — voluntary hop cue for kids on phone, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = JUMP_PLATE_MIN
	plate.color = JUMP_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_jump_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, JUMP_LABEL_SIZE, JUMP_FG, JUMP_LABEL_OUTLINE)


static func apply_kd_plate(plate: ColorRect) -> void:
	## Deepened DOWN plate — knockdown cue for kids on phone, no glow spam.
	if plate == null:
		return
	plate.custom_minimum_size = KD_PLATE_MIN
	plate.color = KD_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_kd_label(label: Label) -> void:
	if label == null:
		return
	apply_outlined_label(label, KD_LABEL_SIZE, KD_FG, KD_LABEL_OUTLINE)


static func apply_damage_pop(label: Label, blocked: bool) -> void:
	## Floating combat numeral — HIT amber vs BLOCK ice, heavy outline for phones.
	if label == null:
		return
	if blocked:
		apply_outlined_label(label, DAMAGE_BLOCK_SIZE, DAMAGE_BLOCK_FG, DAMAGE_BLOCK_OUTLINE)
	else:
		apply_outlined_label(label, DAMAGE_HIT_SIZE, DAMAGE_HIT_FG, DAMAGE_HIT_OUTLINE)
	label.custom_minimum_size = DAMAGE_POP_MIN


static func apply_dummy_plate(plate: ColorRect) -> void:
	## Quiet strip behind dummy chrome — denser wash for busy stages.
	if plate == null:
		return
	plate.custom_minimum_size = DUMMY_PLATE_MIN
	plate.color = DUMMY_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE


static func apply_dummy_cta(button: Button) -> void:
	## Tap-to-cycle CTA under the state plate — thumb-tall, teal, outlined.
	if button == null:
		return
	button.custom_minimum_size = DUMMY_CTA_MIN
	button.add_theme_font_size_override("font_size", DUMMY_CTA_FONT)
	button.add_theme_color_override("font_color", DUMMY_TEXT)
	button.add_theme_color_override("font_hover_color", DUMMY_TEXT)
	button.add_theme_color_override("font_pressed_color", DUMMY_TEXT)
	button.add_theme_color_override("font_focus_color", DUMMY_TEXT)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", DUMMY_CTA_OUTLINE)
	var normal := StyleBoxFlat.new()
	normal.bg_color = DUMMY_FILL
	normal.border_color = DUMMY_BORDER
	normal.set_border_width_all(3)
	normal.set_corner_radius_all(12)
	normal.set_content_margin_all(10.0)
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = DUMMY_FILL.lightened(0.1)
	hover.border_color = Color.WHITE
	var pressed := normal.duplicate() as StyleBoxFlat
	pressed.bg_color = DUMMY_FILL.darkened(0.12)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", hover)


static func apply_dummy_state(label: Label) -> void:
	## Large practice-dummy STATE name — Stand Still / Block High / …
	apply_outlined_label(label, DUMMY_STATE_SIZE, DUMMY_STATE_FG, DUMMY_STATE_OUTLINE)


static func apply_dummy_state_sub(label: Label) -> void:
	## Short kid status under the state name — one quiet coaching line.
	apply_outlined_label(label, DUMMY_STATE_SUB_SIZE, DUMMY_STATE_SUB_FG, DUMMY_STATE_SUB_OUTLINE)


static func apply_dummy_state_plate(panel: PanelContainer) -> void:
	## Quiet dummy STATE plate — glanceable over stage art, no card clutter.
	if panel == null:
		return
	panel.custom_minimum_size = DUMMY_STATE_PLATE_MIN
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = DUMMY_STATE_PLATE
	box.border_color = DUMMY_STATE_PLATE_BORDER
	box.set_border_width_all(PLATE_BORDER_WIDTH)
	box.set_corner_radius_all(12)
	box.content_margin_left = 12
	box.content_margin_right = 12
	box.content_margin_top = 8
	box.content_margin_bottom = 8
	panel.add_theme_stylebox_override("panel", box)


static func apply_training_round(label: Label) -> void:
	apply_outlined_label(label, ROUND_SIZE, TRAIN_ROUND_FG, ROUND_OUTLINE)


static func apply_pause_scrim(rect: ColorRect) -> void:
	## Quiet dim — readable pause CTAs without busy stage bleed-through.
	if rect == null:
		return
	rect.color = PAUSE_SCRIM
	rect.mouse_filter = Control.MOUSE_FILTER_STOP


static func apply_pause_resume_cta(button: Button) -> void:
	_apply_pause_cta(
		button,
		"RESUME",
		PAUSE_RESUME_MIN,
		PAUSE_RESUME_FONT,
		PAUSE_RESUME_FILL,
		PAUSE_RESUME_BORDER,
		PAUSE_RESUME_TEXT
	)


static func apply_pause_quit_cta(button: Button) -> void:
	_apply_pause_cta(
		button,
		"QUIT TO MENU",
		PAUSE_QUIT_MIN,
		PAUSE_QUIT_FONT,
		PAUSE_QUIT_FILL,
		PAUSE_QUIT_BORDER,
		PAUSE_QUIT_TEXT
	)


static func _apply_pause_cta(
	button: Button,
	caption: String,
	mins: Vector2,
	font_size: int,
	fill: Color,
	border: Color,
	fg: Color
) -> void:
	if button == null:
		return
	button.text = caption
	button.custom_minimum_size = mins
	button.add_theme_font_size_override("font_size", font_size)
	button.add_theme_color_override("font_color", fg)
	button.add_theme_color_override("font_hover_color", fg)
	button.add_theme_color_override("font_pressed_color", fg)
	button.add_theme_color_override("font_focus_color", fg)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", PAUSE_CTA_OUTLINE)
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill
	normal.border_color = border
	normal.set_border_width_all(3)
	normal.set_corner_radius_all(14)
	normal.set_content_margin_all(16.0)
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = fill.lightened(0.1)
	hover.border_color = Color.WHITE
	var pressed := normal.duplicate() as StyleBoxFlat
	pressed.bg_color = fill.darkened(0.12)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", hover)


static func apply_setup_prompt(label: Label, ready: bool = false) -> void:
	if label == null:
		return
	var fg := SETUP_READY_FG if ready else SETUP_PICK_FG
	apply_outlined_label(label, SETUP_PROMPT_SIZE, fg, SETUP_PROMPT_OUTLINE)


static func apply_setup_meta(label: Label, ready: bool = false, picking: bool = false) -> void:
	if label == null:
		return
	var fg := LABEL_FG
	if ready:
		fg = SETUP_META_READY
	elif picking:
		fg = SETUP_META_PICK
	apply_outlined_label(label, SETUP_META_SIZE, fg, SETUP_META_OUTLINE)


static func apply_setup_badge(label: Label, fill: Color) -> void:
	if label == null:
		return
	label.add_theme_font_size_override("font_size", SETUP_BADGE_SIZE)
	label.add_theme_color_override("font_color", Color(0.06, 0.08, 0.1, 1.0))
	label.add_theme_color_override("font_outline_color", fill)
	label.add_theme_constant_override("outline_size", 11)


static func apply_mode_tile(button: Button, fill: Color, text: Color) -> void:
	## Oversized mode CTAs — one job per tile, thumb-tall, quiet plate fill, no clutter.
	if button == null:
		return
	button.custom_minimum_size = MODE_TILE_MIN
	button.add_theme_font_size_override("font_size", MODE_TILE_FONT)
	button.add_theme_color_override("font_color", text)
	button.add_theme_color_override("font_hover_color", text)
	button.add_theme_color_override("font_pressed_color", text)
	button.add_theme_color_override("font_focus_color", text)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", MODE_TILE_OUTLINE)
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill.darkened(0.12)
	normal.set_corner_radius_all(14)
	normal.set_border_width_all(3)
	normal.border_color = fill.lightened(0.15)
	normal.content_margin_left = 22
	normal.content_margin_right = 22
	normal.content_margin_top = 18
	normal.content_margin_bottom = 18
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = fill.lightened(0.08)
	hover.border_color = Color.WHITE
	var pressed := normal.duplicate() as StyleBoxFlat
	pressed.bg_color = fill.darkened(0.22)
	var focus := normal.duplicate() as StyleBoxFlat
	focus.border_color = Color(1, 1, 1, 0.95)
	focus.set_border_width_all(4)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", pressed)
	button.add_theme_stylebox_override("focus", focus)


static func apply_mode_hint(label: Label) -> void:
	## Kid-readable OPTIONS / mode tip copy — heavy outline for phones.
	if label == null:
		return
	apply_outlined_label(label, MODE_HINT_SIZE, MODE_HINT_FG, MODE_HINT_OUTLINE)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


static func apply_mode_hint_plate(panel: PanelContainer) -> void:
	## Quiet tip plate under OPTIONS tips — denser wash, one glance strip.
	if panel == null:
		return
	panel.custom_minimum_size = MODE_HINT_PLATE_MIN
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = MODE_HINT_PLATE
	box.border_color = MODE_HINT_PLATE_BORDER
	box.set_border_width_all(PLATE_BORDER_WIDTH)
	box.set_corner_radius_all(12)
	box.content_margin_left = 20
	box.content_margin_right = 20
	box.content_margin_top = 16
	box.content_margin_bottom = 16
	panel.add_theme_stylebox_override("panel", box)


static func pulse_mode_hint(label: Label, plate: PanelContainer = null) -> void:
	## Soft tip pulse when OPTIONS cycles copy — no glow spam.
	if label != null:
		label.modulate = Color(1.0 + MODE_HINT_PULSE, 1.0 + MODE_HINT_PULSE * 0.6, 1.0, 1.0)
	if plate != null:
		plate.modulate = Color(1.0, 1.0, 1.0, 1.0)


static func apply_load_tip(label: Label) -> void:
	## Kid-readable match-start tip under ROUND START / PRACTICE — heavy outline.
	if label == null:
		return
	apply_outlined_label(label, LOAD_TIP_SIZE, LOAD_TIP_FG, LOAD_TIP_OUTLINE)


static func apply_load_tip_plate(panel: PanelContainer) -> void:
	## Quiet loading tip plate — denser wash, one glance strip, no card clutter.
	if panel == null:
		return
	panel.custom_minimum_size = LOAD_TIP_PLATE_MIN
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = LOAD_TIP_PLATE
	box.border_color = LOAD_TIP_PLATE_BORDER
	box.set_border_width_all(PLATE_BORDER_WIDTH)
	box.set_corner_radius_all(12)
	box.content_margin_left = 20
	box.content_margin_right = 20
	box.content_margin_top = 16
	box.content_margin_bottom = 16
	panel.add_theme_stylebox_override("panel", box)


static func apply_move_list_title(label: Label) -> void:
	## Quiet "YOUR MOVES" header on the pause command plate — heavy outline.
	if label == null:
		return
	apply_outlined_label(label, MOVE_LIST_TITLE_SIZE, MOVE_LIST_TITLE_FG, MOVE_LIST_TITLE_OUTLINE)


static func apply_move_list_rows(label: Label) -> void:
	## Kid-readable move rows — name · pad caption, no glyph clutter.
	if label == null:
		return
	apply_outlined_label(label, MOVE_LIST_ROW_SIZE, MOVE_LIST_ROW_FG, MOVE_LIST_ROW_OUTLINE)


static func apply_move_list_plate(panel: PanelContainer) -> void:
	## Quiet command-list plate — denser wash, one glance strip under pause hint.
	if panel == null:
		return
	panel.custom_minimum_size = MOVE_LIST_PLATE_MIN
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = MOVE_LIST_PLATE
	box.border_color = MOVE_LIST_PLATE_BORDER
	box.set_border_width_all(PLATE_BORDER_WIDTH)
	box.set_corner_radius_all(12)
	box.content_margin_left = 18
	box.content_margin_right = 18
	box.content_margin_top = 14
	box.content_margin_bottom = 14
	panel.add_theme_stylebox_override("panel", box)


static func apply_setup_cta(button: Button, fill: Color) -> void:
	## Oversized FIGHT / CONTINUE CTA — quiet plate fill, thumb-tall, no clutter.
	if button == null:
		return
	button.custom_minimum_size = SETUP_CTA_MIN
	button.add_theme_font_size_override("font_size", SETUP_CTA_FONT)
	button.add_theme_color_override("font_color", Color(0.08, 0.1, 0.12, 1.0))
	button.add_theme_color_override("font_hover_color", Color(0.08, 0.1, 0.12, 1.0))
	button.add_theme_color_override("font_disabled_color", Color(0.65, 0.68, 0.72, 1.0))
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", SETUP_CTA_OUTLINE)
	var normal := StyleBoxFlat.new()
	normal.bg_color = fill.darkened(0.06)
	normal.set_corner_radius_all(14)
	normal.set_border_width_all(3)
	normal.border_color = fill.lightened(0.2)
	normal.content_margin_left = 18
	normal.content_margin_right = 18
	normal.content_margin_top = 16
	normal.content_margin_bottom = 16
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = fill.lightened(0.1)
	hover.border_color = Color.WHITE
	var disabled := normal.duplicate() as StyleBoxFlat
	disabled.bg_color = SETUP_CTA_PLATE.lightened(0.08)
	disabled.border_color = Color(0.4, 0.42, 0.46, 0.7)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", hover)
	button.add_theme_stylebox_override("disabled", disabled)
	button.add_theme_stylebox_override("focus", hover)


static func apply_select_cell(button: Button) -> void:
	## Quiet cell chrome: thumb-sized hit target + bright focus ring only.
	if button == null:
		return
	button.custom_minimum_size = SELECT_CELL_MIN
	button.focus_mode = Control.FOCUS_ALL
	var empty := StyleBoxEmpty.new()
	button.add_theme_stylebox_override("normal", empty)
	button.add_theme_stylebox_override("hover", empty)
	button.add_theme_stylebox_override("pressed", empty)
	button.add_theme_stylebox_override("disabled", empty)
	var focus := StyleBoxFlat.new()
	focus.bg_color = Color(0, 0, 0, 0)
	focus.border_color = Color(1.0, 0.96, 0.72, 0.98)
	focus.set_border_width_all(SELECT_FOCUS_BORDER)
	focus.set_corner_radius_all(6)
	focus.set_content_margin_all(2)
	button.add_theme_stylebox_override("focus", focus)


static func apply_health_bar(bar: ProgressBar, fill_color: Color) -> void:
	## Kid-readable life bar — taller fill, denser track, stronger rim.
	if bar == null:
		return
	var fill := StyleBoxFlat.new()
	fill.bg_color = fill_color
	fill.set_corner_radius_all(BAR_CORNER)
	fill.content_margin_left = 2
	fill.content_margin_right = 2
	fill.content_margin_top = 2
	fill.content_margin_bottom = 2
	var bg := StyleBoxFlat.new()
	bg.bg_color = BAR_BG
	bg.set_corner_radius_all(BAR_CORNER)
	bg.border_color = BAR_BORDER
	bg.set_border_width_all(BAR_BORDER_WIDTH)
	bar.add_theme_stylebox_override("fill", fill)
	bar.add_theme_stylebox_override("background", bg)
	bar.custom_minimum_size.y = BAR_HEIGHT


static func apply_button(button: Button) -> void:
	if button == null:
		return
	button.add_theme_font_size_override("font_size", BUTTON_SIZE)
	button.add_theme_color_override("font_color", LABEL_FG)
	button.add_theme_color_override("font_outline_color", OUTLINE)
	button.add_theme_constant_override("outline_size", 4)
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(0.1, 0.12, 0.16, 0.88)
	normal.set_corner_radius_all(8)
	normal.set_content_margin_all(8)
	normal.border_color = BUTTON_BORDER
	normal.set_border_width_all(BUTTON_BORDER_WIDTH)
	button.add_theme_stylebox_override("normal", normal)
	var hover := normal.duplicate() as StyleBoxFlat
	hover.bg_color = Color(0.16, 0.2, 0.26, 0.92)
	button.add_theme_stylebox_override("hover", hover)
	button.add_theme_stylebox_override("pressed", hover)


static func apply_results_scrim(rect: ColorRect) -> void:
	## Same quiet dim as pause — keep rematch/quit readable over stage art.
	if rect == null:
		return
	rect.color = RESULTS_SCRIM
	rect.mouse_filter = Control.MOUSE_FILTER_STOP


static func apply_results_plate(rect: ColorRect) -> void:
	if rect == null:
		return
	rect.color = RESULTS_PLATE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE


static func apply_results_title(label: Label, kind: StringName = &"win") -> void:
	apply_outlined_label(label, RESULT_TITLE_SIZE, banner_color(kind), RESULT_TITLE_OUTLINE)


static func apply_results_score(label: Label) -> void:
	apply_outlined_label(label, RESULT_SCORE_SIZE, LABEL_FG, 7)


static func rematch_caption(training: bool = false) -> String:
	## Versus = REMATCH; training = CONTINUE — same gold primary CTA floors.
	return CONTINUE_CAPTION if training else REMATCH_CAPTION


static func rematch_hint(training: bool = false) -> String:
	if training:
		return "Tap CONTINUE to keep practicing"
	return "Tap REMATCH to fight again"


static func apply_results_hint(label: Label, training: bool = false) -> void:
	apply_outlined_label(label, RESULT_HINT_SIZE, STAGE_FG, RESULT_HINT_OUTLINE)
	if label != null:
		label.text = rematch_hint(training)


static func apply_results_cta_plate(plate: ColorRect) -> void:
	## Quiet wash under rematch/continue + quit — kid glanceable CTA stack.
	if plate == null:
		return
	plate.custom_minimum_size = RESULTS_CTA_PLATE_MIN
	plate.color = RESULTS_CTA_PLATE
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.visible = true


static func apply_results_name(label: Label) -> void:
	## Winner public name on the quiet results nameplate.
	apply_outlined_label(label, RESULT_NAME_SIZE, RESULT_NAME_FG, RESULT_NAME_OUTLINE)


static func apply_results_quote(label: Label) -> void:
	## Kid-readable win quote under the name — one glance strip.
	apply_outlined_label(label, RESULT_QUOTE_SIZE, RESULT_QUOTE_FG, RESULT_QUOTE_OUTLINE)


static func apply_results_name_plate(panel: PanelContainer) -> void:
	## Quiet win-quote plate — readable over scrim, not a card stack.
	if panel == null:
		return
	panel.custom_minimum_size = RESULT_NAME_PLATE_MIN
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = RESULT_NAME_PLATE
	box.border_color = RESULT_NAME_PLATE_BORDER
	box.set_border_width_all(PLATE_BORDER_WIDTH)
	box.set_corner_radius_all(12)
	box.content_margin_left = 14
	box.content_margin_right = 14
	box.content_margin_top = 10
	box.content_margin_bottom = 10
	panel.add_theme_stylebox_override("panel", box)


static func apply_rematch_cta(button: Button, training: bool = false) -> void:
	## Match pause RESUME floors — REMATCH (versus) / CONTINUE (training).
	_apply_pause_cta(
		button,
		rematch_caption(training),
		REMATCH_MIN,
		REMATCH_FONT,
		REMATCH_FILL,
		REMATCH_BORDER,
		REMATCH_TEXT
	)
	if button != null:
		button.add_theme_constant_override("outline_size", maxi(PAUSE_CTA_OUTLINE, REMATCH_OUTLINE))


static func apply_quit_cta(button: Button) -> void:
	## Match pause QUIT floors — secondary menu exit, same thumb target.
	_apply_pause_cta(
		button,
		"QUIT TO MENU",
		QUIT_MIN,
		QUIT_FONT,
		QUIT_FILL,
		QUIT_BORDER,
		QUIT_TEXT
	)
