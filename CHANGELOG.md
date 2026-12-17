# Changelog

## v1.1 (2026-12-17)

Data integrity fixes to `data/KoED.json`. No dialogue content was rewritten except where noted; every fix was checked against the original EmpatheticDialogues (ED) release.

### Format

- `emotion` is now always a list. The 80 handcrafted dialogues stored it as a string (`"jeong"`, `"han"`), which split into single characters when the field was iterated like the other 1,278 entries.
- Every turn now has the same four keys: 644 turns were missing `utter` (now `""`) and 264 turns of handcrafted dialogues were missing `user_id` (now `null`).
- The ED `_comma_` placeholder is decoded to `,` in `utter` (1,841 turns) and `situation`.
- `user_id` is an integer everywhere (2,748 turns stored it as a float, e.g. `27.0`).
- Ten dialogues listed the same label twice (e.g. `["furious", "furious"]`); they now carry it once.
- Leading and trailing whitespace trimmed in `ko_utter`, `situation` and `ko_situation`.

### Structure

- `hit:186_conv:374` and `hit:186_conv:375` were not dialogues: each held one turn (turns 5 and 6) of `hit:186_conv:373`. They are merged back into `hit:186_conv:373`, so the file has 1,358 dialogues instead of 1,360.
- The first turn of `hit:705_conv:1410` ("I love dogs as they are so caring.") had been appended to the end of `hit:686_conv:1372`; it is moved back.
- `utter_idx` restarted or skipped in nine dialogues where turns added during the Korean reconstruction were joined to the ED turns (`hit:16_conv:32`, `hit:161_conv:322`, `hit:176_conv:352`, `hit:267_conv:534`, `hit:302_conv:605`, `hit:36_conv:73`, `hit:4211_conv:8423`, `hit:636_conv:1273`, `hit:976_conv:1953`). Turns keep their order and are renumbered 1..n.

### Speakers

- Wrong `user_id` on added turns, so the same speaker spoke twice in a row or a third id appeared: `hit:478_conv:956`, `hit:232_conv:465`, `hit:17_conv:35`, `hit:2838_conv:5676`, `hit:686_conv:1372`, `hit:1104_conv:2209` (empty string), `hit:1105_conv:2211`, `hit:4819_conv:9639`, `hit:2032_conv:4065`, `hit:100000_conv:78`.
- `hit:368_conv:737`: the English column and speaker ids were shifted by one turn against the Korean dialogue; both are restored from ED.

### Turn content

- `hit:130_conv:261`: Korean turn 1 held the listener's reply and turn 2 was empty. Turn 1 is restored from the dialogue's own `ko_situation` (the Korean of the English turn 1) and the listener's reply moves to turn 2.
- `hit:1014_conv:2029`: Korean turn 2 held the speaker's line and turn 3 was empty. The speaker's line moves to turn 3, and turn 2 (the listener's reply, "That takes a lot of strength ...") is newly written in Korean: "와, 그렇게 침착하게 챙기는 거 정말 대단한 거야. 그런 상황이면 당황해서 아무것도 못 하는 사람도 많잖아."
- English utterances copied from earlier turns into Korean-only added turns are removed: `hit:157_conv:314` (turns 5-8), `hit:339_conv:678` (turns 5-6), `hit:1451_conv:2902` (turn 5).
- `hit:534_conv:1068`: mis-encoded "mÃ¡mÃ¡" fixed to "mámá".

## v1.0 (2025-09-17)

Initial release accompanying the IJCNLP-AACL 2025 paper.
