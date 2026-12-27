# SCRIPT: every moment, second by second
Owner: SCARES. Version 1. Times are the first setting; the live numbers are in `beats.js` and win over this file. t = 0 is the trigger. **HIT** = the frame that must land.

## What we know about the person in front of the screen
They have seen every horror game. So they know: closing a mirror cabinet, a white shape in the corner, the light that comes back, the thing behind you when you turn. We use that. Five laws, checked for every beat:

1. **We hand them the scare they expect and let them take it apart themselves.** They pull the shower curtain, look behind the door, look under the bed. Empty. That costs them their guard, not us.
2. **The game says "done" and then it comes.** The tick on the card, the word disappearing, the prompt gone: that is the moment a player breathes out. No game teaches people to be afraid of the tick.
3. **Their own hand is on it.** The palm on the cloth, the thumb on the lid, the finger on the breaker.
4. **The safe thing breaks.** A covered mirror is safe, until the bathroom. The sheet is hers, until it is over your own head. Looking at her in the light is safe, until the last picture.
5. **One clear shape.** Muted, on a phone, thumb over half the screen: white on dark, one change.

Law of volume: before each HIT the house is `silence`d for 0.35 to 1.2 s (even the fridge). People don't notice the silence; their body does.

## The five or more screams, in order
| # | beat | chapter | what screams |
|---|---|---|---|
| (0) | ice slab past the kitchen window | 1 | the warning shot: harmless, sets the scale, gets the first laugh |
| **1** | **face through the cloth on the bathroom mirror** | 2 | palm on it, after "done" |
| **2** | **the bell while your thumb is on her eye** | 3 | bell at 2 m, and the other eye is open |
| **3** | **the second pair of feet on the stairs** | 4 | the fourth step groans without you |
| **4** | **the sheet comes down over you** | 4 | in the basement YOU are the one under the sheet |
| **5** | **the black phone screen** | 6 | the hand mirror you never thought of |
| **6** | **the bed sits up while you look at it, in sunlight** | 7 | the only rule that kept you safe |
| (7) | the hall mirror finale | 7 | own nerve against her steps |
| + | being caught, 4 kinds; pool hits | 5 | |

---

## 0. IN
**`arrive`** 6 s. Black. Door shuts (behind you, low, heavy), bolt. Wind goes from loud to dull. Picture comes up over 2.5 s from the sound, not with it: first the clocks tick (three of them, not quite together), then the fridge, then the light. Nothing happens. *Nothing* is allowed to happen: this picture is there to be believed. At 5.0 one board upstairs, so soft that chat argues whether it was there.

## 1. THE CLOCKS
**`ice_slab`** once, while the player stands at the fridge and takes or reads the card (needs: within 2.5 m of the counter, kitchen window within 70° of view; else at the kitchen clock).
- 0.0 a low rumble slides across the roof, from the south to the north, right over the head (0.9 s). Eyes go up.
- **0.9 HIT** a slab of ice, white, falls past the window over the sink and bursts on the step outside. Glass rattles, the dishes in the rack ring.
- 1.6 silence. Snow dust drifts behind the pane for 3 s.
- *Expected:* nothing yet, it's the calm part. *Why it works:* it is true, it is explained, and from now on every rumble on the roof makes them look at that window. In chapter 5 the same rumble comes and stops halfway. Nothing falls.

**`clock_stopped`** left 2: one layer of sound is gone, 1.2 s of listening. left 1: the pendulum of the next clock seems louder. **`house_silent`** (left 0): 2.5 s of really nothing, the first in the game. 2.5 one board upstairs. 3.4 a second one, one step closer to the stairs. 5.0 the wind comes back. The player's view is not touched. Nothing is there if they look.

**`machine_dies`** Hal: "…just calling to confirm we" – cut on the *w*, `lights.dip(0.7, 0.85)`, the red 1 dies, one second dark-ish, lamps come back a little browner than before and stay like that. In the window over the sink: only you.

## 2. THE MIRRORS
**`nana_door`** 4 s, first time her open door is in view. Candle, quilt, two feet under a sheet, toes up. The candle flame leans towards the *door* once, as if somebody in the room breathed out. That's all.

**The bathroom is locked from inside, light on.** Whoever tries it before two mirrors are covered hears the latch hold. In a house where you are alone. Through the frosted pane: tube light, and the pale vertical of the shower curtain. After the second covered mirror, and only while the player is further than 3 m away or not looking at it: `door_latch_bath`, the door stands 8° open. The strip of light on the landing says it to those who missed the sound.

**`mirror_hold {id}`** what you see in the glass while your back is to the room. Never the same:
- **hall:** nothing. The stairs behind you, empty, all the way up. (You learn the picture you'll need in chapter 4.)
- **mantel:** the recliner behind you rocks once, 2°, and stops. Turned round: still.
- **cheval:** the glass tips forward in your hands by itself (12° in 0.5 s): floor, your boots, the hem of the dummy's sheet. You push it back up. The dummy stands where it stood. *In the glass* it stood 40 cm nearer.
- **bath / vanity:** own beats.

**`bath_cabinet`** The cabinet stands open, the mirror looks at the wall. You must close it. Everybody alive knows what comes. 0.0 the door swings, the reflection wipes across the room: tub, *closed curtain*, you. Nothing. 0.9 behind the curtain a drop falls into the tub. The curtain is one arm's length behind your back. Most will turn and pull it: empty tub, rubber mat, a grab handle. (If they do: `flags.curtainChecked`, and the drop never falls again.)

### SCREAM 1 `bath_face`
Player at (5.45, 8.0), hands on the cloth, view within 25° of the glass, because the hold ends there. Tube light from above, cloth white, whole picture bright. **This is the poster picture.**
| t | picture | sound | player |
|---|---|---|---|
| -2.5…0 | the hold: cloth goes up, fills the view (expected scare no. 3: when it drops, something will be there), drops | `cloth_throw` | braces |
| 0.0 | covered. Nothing. The dot goes, the tick comes, the line on the card is struck | tick, `cloth_settle` | **breathes out** |
| 0.0–1.05 | both palms still smooth the cloth down the frame, view free but heavy | palms on cotton, tube hum | looks at the cloth because the hands are there |
| 0.65 | | `silence(0.45)`: hum and drip gone | doesn't know why it's uneasy |
| **1.10 HIT** | **a face comes through the cloth, between the hands**, 18 cm deep in 0.12 s: brow, hollows, nose, and then the mouth opens in the cloth. Fingers left and right of it, against your palms | `hit_cloth_face` | |
| 1.12 | view knocked back 7°, exposure +0.4 for 80 ms | `you_gasp` | screams |
| 1.52 | sucked back INTO the glass, cloth goes hollow, deeper than the frame is | cloth drawn into a bottle | |
| 1.70 | cloth falls flat, sways | | |
| 1.95 | your own back hits the shower curtain: all rings rattle behind you | `curtain_rings` | **second scream, spins round: nothing** |
| 3.4 | tube steadies. The cloth hangs. It has a wet spot, the size of a mouth | drip | |
- *If they turn away early* (view more than 30° off before 1.10): the HIT waits up to 2.6 s for the view to come back; if it doesn't, the cloth is already bulging silently when they look next, and goes flat *while they look*. That is the quiet version, and it's not worse.
- *Reduced flashing:* no exposure kick. The face does the work.
- *Clip:* white cloth, two hands, face. Three seconds. Works without sound, works as a still.
- *Why on somebody who knows it all:* three expected scares were offered (cabinet, curtain, cloth falling) and each turned out empty. It comes after the game's own tick, out of the very thing that is meant to protect you. From here on, every covered mirror in the house is a problem.

### `vanity` – the audience sees it first
Player at the stool (3.60, 3.95) facing east. Left wing: her, lying. Middle: you. Right wing: her, lying. Verified geometry: only the wings show the bed.
- No sound. No music. No help. This scene is made for the chat that types RIGHT MIRROR in capitals.
- The game waits until the right wing has been looked at once (0.4 s) while she lay there. Then, the first time the eye is off it for more than 0.8 s (the hands make you look left and centre: left wing is covered first): **in the right wing she sits.** In the left she lies.
- Eye on it for 0.7 s: under the cloth the head turns to you, 1.6 s, no hurry. You lean in to the glass by yourself while it turns, and back out when you look away.
- You turn round: she lies there. But the sheet is still sinking (`lie_settle`, 0.8 s), and it makes the tiniest sound of cotton.
- Back to the glass: both wings, lying. Next look away: she sits again, and now she's on the edge of the bed, feet on the floor.
- Cover the last wing: as your cloth comes down over it, *she lies down*, at exactly the speed of your hands. Cloth and she arrive together.
- *Never seen it?* Then as the last wing is covered the candle behind you goes low for 0.4 s, and one bed spring. Good enough; it's in the clips of others.
- *Clip:* two pictures of the same bed, one with somebody sitting.

## 3. THE PENNIES
**`penny_first`** max 14 s. Face at 30 cm, candle left. Your thumb closes the left lid. You take it away: the lid creeps up again a crack (dead lids do). Thumb again, penny on it, metal on skin. Then the longest silence of the game, 6.5 s: candle, your own breath. At 3.2 a small sigh leaves her mouth (`her_sigh`; air leaves the dead when you move them). *Expected:* she grabs the wrist, the eyes fly open. Nothing. At 6.5 "Second penny."

### SCREAM 2 `phone_ring`
Fired by the hold for the second eye, at 45 to 65 % of the hold (random), when the face is nearest (25 cm).
| t | picture | sound |
|---|---|---|
| -0.8 | hold is running, view creeps in, field of view 70 → 58 | `silence(0.8)` |
| **0.00 HIT** | hand jerks, whole view jumps 5 cm back, candle ducks to 25 % | **`phone_bell_ext`** on the landing right behind the door, brutal, no lead-in |
| 0.10 | **the uncovered eye is wide open and looks at you.** Not at the ceiling. At you | bell |
| 0.48 | candle back: the eye is half shut again, looks at the ceiling | bell |
| 2.0 | bell stops. 4 s pause. You look at the eye | ringing in the ears, `you_breath_after` |
| 6.0 | bell again, and now you still have to press the lid shut and lay the penny **while it rings** | |
- *Why:* everyone waits for her hand. It's a telephone. And when they laugh about the telephone, they ask the chat: "was her eye open?" The clip answers.
- The bell rings 2 s on, 4 s off until lifted. The nearer you come to the kitchen, the more the kitchen bell takes over.

**`phone_call`** 45 s. Receiver up: bell dies mid-stroke. Crackle 2.0. Nana (4.0 to 16): "Honey? I can see the light on upstairs. …" 1.8 s of line. "Who's that up there with you?" Click. Dead line, no tone. Table lamp behind you is the only light.
- +2.2 above, to the south, where her bed is: **penny, roll, settle** on wood. +5.4 the second one. (From here on every player knows this sound.)
- +8.2 bed spring. +9.4 bare feet, slow, 0.85 s a step: out of her room, along the landing, into the sewing room. Over your head. The lamp starts to sway when she is above the table, dust falls through its cone.
- **She walks to where you stand.** Not to a fixed point: the steps follow the player's own position through the ceiling. You stop: one more step, she stops. You go left: she goes left, 0.35 s late. Up to 12 s. Streamers will play with it: that is the clip. She's a reflection; the ceiling is the glass.
- Then nothing for 3.5 s. Then **one knock from above, right over your head.** Then nothing any more, and you have to go up.

## 4. SHE'S UP
**On the stairs up.** Between steps 6 and 8 your eyes pass the height of the upper floor, and through the balusters you look along the boards at the gap under her door: candlelight, and in it **the shadows of two feet.** If you stand still they stand still. With the next step up they go away to the left. No sound.

**`bed_empty`** 10 s. Her door is shut (you left it open). Hold the knob. It opens: candle, bed, empty, the hollow in the pillow, the quilt flat, both pennies on the floor, *side by side*. The door has room behind it: everyone looks. Nothing. 2.5 s after the first look at the bed (or 6 s after entering):
- 0.0 the arc down the road, blue-green through the lace, 0.25 s. Lamps on the landing die, the fridge below runs down, the house exhales (`power_down`, 1.8 s).
- 2.1 only the candle. 3.4 **somebody blows it out.** `her_blow`, at the wick, a real little puff.
- 3.5 black for 2.4 s. Cloth, somewhere. Nothing touches you.
- 5.9 torch. *Expected: her face in the first light.* It shows the empty bed. The vigil chair has turned: it now looks at the door.

### SCREAM 3 `stairs_mirror`
Geometry does it: from the stairs the mirror shows people **from the feet up**. On step 5 you see your own boots, on step 4 your legs, on step 3 to the chest, on 1 all of you. Whoever is three steps above you comes into the picture on step 4 with her feet, on step 3 to the knees, on 2 to the hips, on 1 whole.
| when | picture | sound |
|---|---|---|
| top step | the hall mirror below is covered, you did it yourself | |
| step 12 | the cloth slides off and falls in a heap that could be somebody crouching. *That* is what they watch now, all the way down | `cloth_slide_heap` |
| step 9 | a last fold of the heap sinks | tiny |
| step 5 | in the glass: your boots, your torch as a glaring star | |
| step 4 | the fourth step groans under **you**, as always. Above your boots in the glass, behind them: **two bare grey feet** | `stair4_groan` |
| step 3, 2 | you go down, they go down. Hem. Knees. | your step, and 0.12 s later one without a shoe |
| step 1 + 0.55 s | you stop. **The fourth step groans again.** | `silence(0.35)`, `stair4_groan` |
| **+0.62 HIT** | **the transformer arcs outside: blue-white light through the stair window for 0.3 s, and she fills the mirror right over your shoulder**, white, and in the glass *she's still coming* | `hit_mirror_stairs` |
| +0.95 | dark, torch only. In the glass: another step, 0.32 s each, nearer | bare steps |
| you turn | she stands three steps above you, higher than you, still. Cloth swings out. In, out over the mouth | `her_stop`, breath |
- Looks at her for 1.6 s: rule learnt. Looks in the mirror: she comes. Reaches you: `caught`.
- *Doesn't look at the glass?* The groan of step 4 still comes behind him; HIT when he turns or after 2.5 s: the arc throws her shadow down the stairs, over him, onto the front door.
- *Goes down backwards* (there's one in every hundred): she waits at the top, still, and moves in every flicker of the torch; the HIT is the back against the mirror frame.
- *Stops on the way* : she stops. *Runs:* she's at his heels, HIT at the bottom without the wait.
- When she lets go: torch off for 0.7 s, on: stairs empty, heap of cloth gone.
- *Clip:* own boots, and behind them the second pair. A still that needs no explanation.
- *Why:* the veteran watches the heap and the whole mirror for a face. What he gets are feet, early, in the corner, and the realisation comes from inside. The bang comes after he already knows.

- *Players who turn back, stop or run:* she never gives up on the stairs. Back at the top = she is gone, and there again when you come down. If nobody looks at the glass she waits on step 4 and breathes, later knocks once. The scream only comes to eyes that are there.

### The basement: `breaker`, `feet`, SCREAM 4 `sheet_over`
You part rows A (5.38) and B (3.90) with your arm. Every sheet that goes past covers the view for a third of a second. Nothing.
Ten breakers, face to the wall. Pale wall beside the box.
- **Breaker 3:** bulb behind you on for 0.45 s. Your shadow on the wall in front of you. Sheets. Off.
- **Breaker 6:** on for 0.6 s. Your shadow. The sheets sway a little (you walked through them). Off.
- **Breaker 9 = `feet`:** on for 0.9 s. **Two shadows on the wall. The second is taller than you.** Off. **Then something small falls out of the box: a penny. Old houses had one behind the fuse.** It hits the concrete, rolls past your boot into the dark behind you, 1.6 s, and your eyes go with it (the view helps, your hand on the mouse wins). *A penny. You laid two of them on her eyes.* It slows, spins, lies down **against a bare toe.** Torch: three white sheets in row B. Under the middle one: **feet.** Bare, grey, toes to you, 1.4 m away. No sound. No hit. As long as you look, nothing moves but the cloth where the mouth is. Law: this is not a jump, this is where the stream goes quiet.
- **The feet wait for your eyes**, up to four minutes. You see them: the hum goes, you bend towards the penny. After 1.7 s of looking the flashlight fails for 0.23 s, one step on concrete, light: **she stands half a metre nearer, her toes on the penny**, right in front of your own boots (never closer than 0.5 m). Look away and she stays where she is.
- One breaker is left, and it is behind you. **You must turn your back to the feet to throw it.** (0.8 s hold.) If you do: at 60 % one step on concrete.
- **Breaker 10:** light, real light, everywhere. Turn round: no feet. Only sheets. Tick on the card. *Breathe out.*
- You go back through row B. Nothing. Through row A, the last one, the stairs right there:
| t | picture | sound |
|---|---|---|
| 0.0 | your arm pushes the cloth aside, as before | cloth |
| 0.15 | | `silence(0.3)` |
| **0.45 HIT** | **the sheet comes off the line and down over your own head. All white.** | `hit_sheet_over`, the world goes dull |
| 0.7 | linen 13 cm from your eyes, every thread, the bulb swinging behind it, folds that pull in with your breath | own breath, loud, inside |
| 1.1 to 2.6 | **somebody comes between you and the bulb.** Far, small, soft; then near, large, sharp, the head going over to one side as if she were trying to see who is under there | the second breath, against yours, from 1.5 |
| **2.8** | **beside the head a hand comes through the light and presses into the cloth, five thin fingers, on your face** | cloth, the breath stops |
| 3.4 | the cloth is torn off you (your hands) | cloth, air |
| 3.7 | the lit basement, empty. The sheet in your hands. Row B sways | |
| 4.0 | upstairs the basement door shuts, softly | latch |
- *Why:* they watch the feet, they watch row B, they counted. The sheet they've already been through once is the one. And no game has put *you* under it: for two seconds you are what lies upstairs.
- *Goes round by the furnace instead:* same HIT at row A's end, the sheet is taken by the shoulder; if he passes no sheet at all, it falls from the clothesline over the foot of the stairs.
- *Clip:* light through linen, a head that tilts, a hand. The thumbnail is the hand.

## 5. THE HUNT
Her brain: section 10. **`hunt_start`** 6 s: with half the light back the landing lamp burns. You come out of the basement door; at the far end of the hall, before the front door, she stands. Still. Mirror beside her: in it, her back, and she's walking *away*. The lamp goes out and on (0.4 s). Gone. One penny rolls, upstairs. Now you know she's up there. Or was.

**`photo {id,left}`** seven, each with its own thing, never two of a kind in a row:
- p2 on the TV: the dead screen shows the room and you. As the frame goes down, the screen flashes static 0.25 s: the recliner is occupied. (Real picture, she sits there if the brain allows, else only in the glass.)
- p3 beside the recliner: the glass of the frame, as you turn it, mirrors the lamp and white behind it.
- p1 mantel: covered mirror above it. The cloth breathes in, once.
- p4, p5 on the stairs: hand on the frame, feet on the stairs: the fourth step.
- p6 beside the sewing-room door: the dummy in there has its back to you. When you have turned the photo, its front.
- p7 at her bed: the picture has a gap where she stood in all the others. The bed has the shape again. Under the sheet: pillows. (Of course they lift it.)
- **`hunt_end`** the last photo: 3 s nothing. All five covered mirrors in the house breathe out at the same time. Then the furnace comes on, like a house.

**`caught`** 1.2 s to turn. 0.0 breath at one ear (left or right, true side), light sinks to 35 %. 0.35 white at that edge of the picture. Turn to it (> 60 % of the way) before 1.2: *saved*, she stands there, 30 cm, still, breath in the cloth, and you have to walk backwards. Too late: HIT, four kinds in fixed order, first the best: (1) face full screen 0.4 s, bare, eyes wide; (2) sheet over your head from behind, black; (3) she's suddenly in front, not behind; (4) no hit at all: light out, "shh", chair. The fourth is for the ones who got used to it.

## 6. THE MESSAGE
**`message`** Hal, whole: "…we collected your grandmother at four this afternoon. She's resting here with us. We're sorry for your loss." Beep. Everything in the room goes on as before, that's the scene: the fridge hums, the lamp burns. 2.5 s. Chair 1 behind you: `chair_scrape_small`, so soft that only headphones have it.

### SCREAM 5 `kitchen_chair`
Player at the phone wall (4.05, 7.7), his own phone held up in both hands, eyes on it, back to the table.
| t | picture | sound |
|---|---|---|
| 0.0 | "did you do the list" | buzz |
| 2.4 | "good" | buzz |
| 5.0 | "now go and sit with her" | buzz |
| 7.4 | the screen dims, as phones do | |
| 8.4 | **screen off. Black glass. In it: your hood, the lamp, the table, and on the pulled-out chair somebody in white.** | fridge stops |
| 8.4–10.2 | nothing. Time to see it | `silence` creeping |
| 10.2 | in the glass she stands up. Not leaning forward. Like a lift | one chair leg |
| **11.1 HIT** | **in the glass she's at your shoulder, white fills the phone** | `hit_chair` |
| 11.1 | phone drops out of the picture; view pulled round 30°, rest is yours | |
| turn | she stands one arm's length away, still. Behind her the empty chair rocks | breath |
- *Turns round before the HIT:* she is where the glass had her: on the chair, or half up (frozen in a position nobody can hold). HIT is then his turn: `hit_chair` softer, light dips.
- *Way out:* backwards round the table to the hall door. She may not be let out of sight. That's the exam in the rules, and it leads to the choice.
- *Why:* everyone expects her when they turn round. Nobody expects the telephone. After this night people look at their own black screen.

## 7. TWO ENDINGS
**`vigil`** 70 to 90 s. You sit (1.65, 3.45), look at the bed, window behind it. The head is free. Blue: the lace, the outline of the sheet. Grey: the wallpaper gets its flowers back. First gold: on the ceiling, then the bedpost, then the sheet, and it glows. Dust. A bird, one. Ice drips. The candle's smoke. The chord. Nothing wrong in this minute, not one thing. It must be so beautiful that someone in the chat writes "wait is that it?"
Then your phone, softly. Hal, kind, tired: "Morning. We're so sorry, just checking you got our message. We collected her yesterday at four." 1.2 s. "…Hello?"
### SCREAM 6 `bed_sits_up`
| t | picture | sound |
|---|---|---|
| 0.0 | "Hello?" The bed lies in the sun. You look at it. **You know: as long as you look, in the light, she can't move.** | bird stops |
| 2.6 | | `silence(0.9)` |
| **3.5 HIT** | **while you look at it, in full sunlight, the sheet sits up.** 0.42 s from lying to sitting, stops dead. Against the window the cloth is thin: a head, a jaw | springs, `hit_situp` |
| 3.95 | the head turns to you, 0.16 s | |
| 4.15 | the cloth is sucked in over the open mouth | one long breath in |
| 4.35 | black. Breath cut off. | nothing |
| 5.8 | SITTING UP | |
- *Doesn't look at the bed at 3.5?* Wait up to 4 s for it, nudge with one spring. Then do it at the edge of view: worse.
- *Why:* for twenty minutes we taught one rule that keeps you alive, and we never broke it. We break it once, in the light, in the last second.

**`mirror_finale`** max 90 s. Uncover the hall mirror, stand on the mark (6.45, 1.15) facing it, back to the stairs. In the glass, at the top edge: two feet. She takes the stairs one by one, her pace depends on nothing but your nerve: as long as only the glass sees her, she comes. 16 steps, 1.15 s each at the top, 0.5 s at the bottom. The fourth step groans. Then boards. In the glass the hem is behind your boots, the white is over your shoulders, the cloth of her mouth moves your hood. Window to step aside (A or D, or the mouse is not enough): from 0.95 m to 0.32 m, about 1.3 s.
- Too early: she stops, stands, turns her head after you. Steps back up five steps when you're back on the mark. (Costs 8 s, not the game.)
- Too late: `caught`, restart on the mark.
- The last step: she stands 0.7 m behind you, nothing but glass and breath, 1.9 s. That is your time to step aside. It counts from her third stair down: 0.25 s if you don't look at her, 0.7 s if you do (a wink of the light helps her past your eyes).
- Right: she's between you and the glass, face to face with herself. 0.5 s nothing. In the mirror stands **an old woman without a sheet, mole on the proper side, looking kindly at nobody.** Then **HIT**: the sheet is ripped off her into the glass, crack from top to bottom, and in front of the mirror there is no one. Silence. The three clocks start ticking.
- Turned round while she comes: she stands still, wherever she is. Fine. But then nothing goes on either.

**Over your shoulder.** In the glass your own head hides 4 degrees to each side. From stair 8 down she moves to one side (the wall side while there is room), so at the end her head stands just above your shoulder, not behind your head.

**Walking out of the finale.** Stand still off the mark for 14 s and she comes all the way. Seven seconds off the mark and she no longer waits: she comes after you, 1.3 m behind, wherever you go. Back on the mark the storm takes the light for half a second, and she starts again from step 9. Only time spent on the mark counts, nobody wins by dawdling.

**`reflection_stays`** Morning. Ruth: "Honey, who let you in?" You go to the front door; the mirror is at your right hand. Hold the knob: view comes round to the right by itself, slowly, 35°. In the cracked glass you stand. You let go of the knob (your hand comes down in front of you). In the glass your hand stays up. 1.4 s. Then it, too, lets go. The hood turns its head and looks at the front door. Title. No hit. The house is quiet, and they'll see it again in the bathroom at home.

---

## 8. The pool: small wrong things nobody points at
Rules: never inside 25 s of a set piece; only out of view or in a blink of the light; each once a night; weighted lottery with the seed of the night, about 11 of 26 per run. `pool.js` holds them as data: chapter from/to, room, condition, weight, tension.
Quiet: chair 1 pulled out further (4 stages through the night) · hollow in the recliner deeper · a door you left open is shut (or the other way) · five coats, then six · the angels in the cabinet face the wall · her slippers at the top of the stairs, toes down · the dummy turned 25° · a wet bare footprint beside your boots · the wall clock you stopped shows another time, still stopped · bathroom tap runs, thin · a drawer open with only spoons in it · the TV's dead screen has a hand-wiped patch · the card on the fridge again, though you have it in your pocket · the photo on the stairs hangs straight again after you turned it.
Heard: three notes of the music box · a knuckle on a window upstairs · the bedspring · roof rumble that stops halfway · the letter slot, once · somebody hums the hymn in the next room and stops when you do.
Medium (at most three a night, never two within 100 s): a door-crack with four fingers round its edge, gone in a blink · the sixth coat is white and when the light comes back there are five · TV static and the recliner is occupied · a covered mirror breathes as you pass · a knob turns slowly, all the way, and back · the basement door stands open; you bolted it.

## 9. Pacing director
Tension 0..100. Rises with darkness, her distance, silence, time without anything (0.35 per s), falls after a hit (to 25) and in light rooms. Keeps the curve: **build 60 to 100 s, peak, 20 to 35 s of real peace.** Forbids: two hits within 45 s (scripted ones win), anything within 6 s after a checkpoint. Insists: something small at least every 100 s, one false alarm at least before each hit. In the hunt it holds her leash (section 10).

## 10. Her brain in the hunt
- **Rule 1 / 2:** `seen` = in view, not hidden, light at her ≥ threshold. Seen: frozen in the frame, cloth swings out. Not seen, or dark: she comes. She needs 0.18 s of not being seen to start and stops within a frame.
- **Rule 3:** in a mirror only: she walks, and you see it.
- **Doors:** she opens them, one hand high on the edge, 1.1 s, you hear the latch. A shut door is worth about 4 s. Closets don't hide you, she's no monster that searches; she knows where you are, like someone who lives there.
- **Her pace:** 0.55 m/s far away, 1.0 near, a rush of 2.2 m/s only over the last 2.5 m and only if you haven't seen her for 3 s. You walk 1.5, so walking away always works; standing never does.
- **You can always work it out:** her steps, the drag of the cloth, step 4, the boards on the landing, breath within 2.5 m. She never comes nearer than 2.5 m without having been heard at least twice.
- **Waiting spots**, when you must come to her: end of the landing, behind the shower curtain (feet under it), in row B, on the recliner, behind the open door of Nana's room, in the bed. She goes there when you're on another floor, at most every 90 s; then she keeps still and *lets you see her first*.
- **Backing off:** after a caught/saved/near moment she leaves: 18 to 40 s, longer if you were caught twice. You hear her go: up the stairs, a penny.
- **Anger** 0..1 with each photograph: faster, less leash, shorter peace, lamps die on her way (she doesn't switch them off, they go when she passes).
- **Never:** appears in view, vanishes in light in view, comes through walls, stands in the player's only way out without another one, gets the player within 6 s after waking.
