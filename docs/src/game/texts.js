// Every written word the story itself says. CHECK may polish the texts, ids stay.
export const RUTH = {
  arrive: ["Funeral home can't get up there till morning, roads are solid ice. Thank you for sitting up with her. Her card is on the fridge. Please do it the way she wanted."],
  clocks: ['Three clocks. Kitchen, mantel, and the big one in the hall. She always said a clock should not run in a house where somebody is waiting.'],
  mirrors: ['Sheets are in the linen closet at the top of the stairs. Use the white ones.', 'All the mirrors honey. Five of them.'],
  pennies: ['She kept two pennies in the little dish by her bed'],
  breakers: ['Power just went out on the whole hill. If hers does not come back, the breakers are in the basement, behind the wash. All ten.'],
  pictures: ['Did you do the pictures yet', 'There are seven. Face down, all of them.'],
  after: ['did you do the list', 'good', 'now go and sit with her'],
};
export const SAID = {
  hal_cut: ['HAL', 'Hi, this is Hal from the funeral home, just calling to confirm we'],
  hal_full: ['HAL', "Hi, this is Hal from the funeral home, just calling to confirm we collected your grandmother at four this afternoon. She's resting here with us. We're sorry for your loss."],
  nana_1: ['NANA', 'Honey? I can see the light on upstairs.'], nana_2: ['NANA', "Who's that up there with you?"],
  hal_dawn: ['HAL', "We're so sorry, just checking you got our message. We collected her yesterday at four."],
  ruth_dawn: ['AUNT RUTH', "I'm twenty minutes away. Honey, who let you in?"],
};
export const TASK = {
  card: 'Read the card on the fridge', clocks: 'Stop the clocks', sheets: 'Fetch the sheets from the linen closet', mirrors: 'Cover the mirrors', pennies: 'Take the two pennies from the dish by her bed', eyes: 'Pennies on her eyes', phone: 'The telephone is ringing', look: 'Go up and look', breakers: 'The breakers are in the basement', back: 'Go back up', pictures: 'Turn the pictures down', sit: 'Sit with her till it is light', choice: 'Sit with her. Or show her herself in the hall mirror', finale: 'Back to the stairs. Watch the mirror. Step aside at the last moment', front: 'Somebody is at the front door',
};
// When the first words did not help (chapter 0 only: nobody knows the house yet)
export const AGAIN = { card: 'Did you find the kitchen. Go past the big clock, it is the last door on the left. Her card is on the refrigerator.' };
// After a good minute without progress the thing that writes as Aunt Ruth helps. It knows exactly what is still missing. The later, the less it bothers with capitals.
export const NUDGE = {
  card: 'On the fridge honey. The kitchen is past the big clock.',
  clock_kitchen: 'The kitchen one is still going', clock_mantel: 'The little one over the fireplace is still going', clock_grandfather: 'I can still hear the big one in the hall',
  sheets: 'Top of the stairs, the closet right next to her room',
  mirror_hall: 'The one by the front door is still open', mirror_mantel: 'The one over the fireplace', cabinet_bath: 'There is one inside the bathroom cabinet. Close the little door.', mirror_bath: 'You closed the cabinet. Now cover it.', mirror_cheval: 'There is a tall one in the sewing room', mirror_vanity: 'The one on her vanity. She can see it from the bed.',
  pennies: 'The little dish, on the table next to her', blanket: 'Fold the sheet back from her face honey', eyes: 'Close them first', penny_1: 'One on each eye', penny_2: 'There are two of them',
  phone: 'Is that the telephone', bed: 'go up and look at her', breaker: 'under the stairs, the narrow door. all the way down, behind the wash', hall: 'come back up',
  photo_p1: 'there is one on the mantel', photo_p2: 'there is one on top of the tv', photo_p3: 'there is one next to the armchair', photo_p4: 'there is one at the bottom of the stairs', photo_p5: 'there is one at the top of the stairs', photo_p6: 'there is one by the sewing room door', photo_p7: 'there is one right next to her bed',
  machine: 'never mind the machine', vigil_chair: 'she is waiting', mirror_hall_late: 'and leave the one in the hall covered',   // it forbids what would save you
};
