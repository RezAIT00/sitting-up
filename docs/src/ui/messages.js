// Aunt Ruth's thread. The real Ruth signs every message. What writes from 9:41 pm on does not. Nobody ever says so.
// me:true = you. day/time are what the phone shows.
export const HISTORY = [
  { day: 'Sunday', time: '6:12 PM', text: 'Nana says thank you for the slippers, she has them on right now. Come see her when the weather lets you. Love, Ruth' },
  { me: true, time: '6:30 PM', text: 'Give her a kiss from me' },
  { day: 'Today', time: '2:52 PM', text: 'Honey, it’s Nana. She went in her sleep after lunch, real peaceful. I’m so sorry to tell you like this. Love, Ruth' },
  { me: true, time: '2:58 PM', text: 'I’m coming up' },
  { time: '3:05 PM', text: 'Please don’t drive in this. I am taking care of everything. We’ll call you in the morning. Love, Ruth' },
  { me: true, time: '3:06 PM', text: 'I want to see her' },
];
// What comes during the night is written in game/texts.js (RUTH, by key). Here only the clock and the battery that belong to it.
export const WHEN = { arrive: ['9:41 PM', .31], clocks: ['9:52 PM', .29], mirrors: ['10:18 PM', .25], pennies: ['10:52 PM', .2], breakers: ['11:37 PM', .16], pictures: ['12:14 AM', .12], after: ['1:26 AM', .06] };
