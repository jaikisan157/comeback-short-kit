# `build/staging_final.json`

This one file describes the whole video. `tools/render.py` draws from it. Look at the example episode for full entries.
Positions are pixels in the 1080x1920 frame: `bbox` = `[left, top, right, bottom]`. Times are seconds from the start of the video.

```json
{"format": {"width": 1080, "height": 1920, "fps": 30.0, "duration": 59.93}, "shots": [ ... ]}
```

`duration` = the length of the voice file. Shots follow each other with no gaps.

## Shot

| Key | Meaning |
|---|---|
| `shot`, `start`, `end`, `words` | Number, times, the spoken line |
| `background` | See below |
| `elements` | Animals or objects, crowd included |
| `props` | Other cutouts (stamp, net, hand) |
| `graphics` | Drawn badges and marks |
| `ground`, `perches` | Where things can stand, if you zoomed the background. Otherwise `layout/<bg>.json` is used |
| `still_t` | Time of the still picture (default: 0.15 s before the end) |
| `ref_t` | Time in `ref/reference.mp4` to compare with |

## Background

- `file`: a 1080x1920 picture in `layout/bg/`
- `treatment`: `sharp`, `blurred_6px`, `darkened_40` (percent)
- `bg_zoom`: `{"scale": 1.5, "anchor": "bottom"}` (`top`, `center`)
- `overlays`: `[{"file", "size": [w, h], "center": [x, y]}]`, pictures glued on, such as a globe
- `camera`: `{"fn": "none"}` or `{"fn": "camera_2d", "t0", "duration", "zoom0", "zoom1"}`

## Elements and props

| Key | Meaning |
|---|---|
| `cast`, `src` | Name in `characters/cast.json`; path of the picture |
| `role` | `hero`, `crowd` or `prop` |
| `bbox`, `feet_anchor`, `layer` | Place, point where the feet touch, drawing order (higher = in front) |
| `eyes` | `true` = cartoon eyes (heroes only) |
| `eye_centers_px` | Where the eyes are in the frame, for the checker |
| `silhouette` | `"#FFFFFF"` = flat colour shape, for count grids |
| `opacity`, `red_circle`, `shadow`, `bottom_fade` | Extra looks. `bottom_fade: 0.35` fades out the lowest 35% |
| `edge_cut`, `airborne`, `held_by` | True exceptions for the checker: leaves the frame / flies / is carried by the element with this `id` |
| `motion` | See below |

| Motion `fn` | Use | Keys |
|---|---|---|
| `pop_scale` | Pop in | `t0`, `duration` 0.18, `overshoot` 1.2 |
| `slide_in` | Enter from a side | `t0`, `duration`, `p0`, `p1`, then `then`: `idle_bob` or `lunge_offset`, or `with`: `hop_offset`; `retract_t0` to leave again |
| `idle_bob` | Breathing | `t0` |
| `hop_offset` | Walking or running | `t0` |
| `stamp_slam` | Stamp hits | `t0` |
| `eye_state` | Blink or droop | `blink_times`, `droop` |

Also: `eyes_pop_t0` (eyes appear), `vanish_t0` (element disappears). Crowd: start each one 0.03-0.08 s after the last.

## Graphics

Each has `type`, `bbox`, `t0`, usually `text`, and `motion`.

`story_badge` (#1), `name_tag`, `callout_badge`, `warning_badge`, `year_label`, `counter_badge` (rolls with
`{"fn": "counter_value", "start_val", "end_val", "t1"}`), `red_x`, `question_mark` (both use `marker_pop`), `ink_stamp`,
`floating_hearts`, `measure_bar`, `chalkboard` (`tally_t0`), `flag_pin` (`bands`: list of RGB colours, top to bottom).

## `layout/<bg>.json`

`ground`: lines of `[x, y]` points where feet can stand. `perches`: single points. `scale`: `[{"x", "y", "px_per_m"}]`, how many
pixels one metre is at that spot. `horizon_y`.

## `characters/cast.json`

`"fox_left.png": {"src": "characters/fox_left.png", "feet": [x, y], "head_top": [x, y], "height_m": 0.4, "facing": "left",
"eyes": [{"x", "y", "r"}]}`, in pixels of the cutout. `tools/draw_eyes.py` adds `eyes_file`.

## Check it

`python tools/check_staging.py episodes/<name>` must end with `0 FAIL line(s)`. It finds floating feet, things outside the frame,
heads under captions and covered faces. It can't judge size, light or taste, so look at the stills too.
