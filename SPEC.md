# Broke Bois Secret Santa: full spec

This file describes everything needed to rebuild the site exactly. The working reference build is `site/index.html` (plus `site/adapter.js`). When this spec and the code disagree, the code wins. Screenshots of every screen are in `screenshots/`.

---

## 1. What it is

A private Secret Santa site for five friends, called the **Broke Bois** (Aisu, Basu, Harshit, Samanyu, Tushar). A sixth friend, Krithin, is in Dubai and sits this one out, which the site jokes about.

Gifts are bought on **Amazon India** and shipped straight to the giftee's home. The site's one job is to make the draw **leak-proof**: nobody, including whoever presses Draw and the site owner, can see who got whom. (The group's last attempt on Blinkit got spoiled within a day when someone revealed it.)

The look is a **Delhi hip-hop (DHH) record booth**: dark concrete, red accents, Devanagari stamps and a playable vinyl turntable spinning the track **11K**.

## 2. Key dates (all IST, Asia/Kolkata)

| Constant | When | What it gates |
|---|---|---|
| `DRAW_OPEN` | Sat 19 Dec 2026, 6:00 PM | Draw button unlocks (also needs all 5 complete) |
| `ORDER_BY` | Tue 22 Dec 2026, 11:59 PM | Order deadline shown everywhere; nudges after |
| `LAST_ETA` | Thu 24 Dec 2026 | Latest Amazon delivery date allowed when marking ordered |
| `DROP` | Fri 25 Dec 2026, 12:00 AM | Unmasking opens; the chain wall appears; countdown ends |

Dates are always written day-month: "19 Dec, 6 PM", "Tue, 22 Dec".

## 3. Users and access

- **Site password:** the whole site, including the MP3, sits behind one shared group password. The reference build doesn't include this because it ran inside Claude; the new deployment must add it at the host level so nothing, including `/audio/11k.mp3`, loads without it.
- **Who's who: name + secret code** (no email or Google login):
  - First visit: a full-screen dialog titled "कौन है बे?" / **WHICH BOI ARE YOU?** shows five name chips. Tap your name and set a secret code (6+ characters, typed twice).
  - The phone remembers you (the derived key is kept in localStorage under `bb-santa-26-session`).
  - On another phone, tap your name and enter the same code. A wrong code shows "Wrong code. Try again."
  - Once a name has a code, nobody can enter as him without it.
  - The footer shows "You're Basu on this phone · Switch boi".
- **Owner:** the player named `Aisu` sees **Booth controls**: Reset the draw, Remove (a player from the lineup), and Reset his spot (wipes a player's code and details when he forgets the code or someone grabbed the wrong name). Typed confirmation `reset` is required for destructive actions.

## 4. Screens and states, top to bottom

### 4.1 Header (sticky look, not sticky position)
- Left: red dot with a soft red halo, then **BROKE BOIS** (Anton 24px), then **कंगाल लौंडे** (Yatra One 15px, muted).
- Right: countdown label and four LED boxes (d, h, m, s). Each box is black, 1px border `--ln`, radius 6px, Anton 20px digits with a tiny unit letter.
  - Before the draw opens: "Draw opens in" counts to `DRAW_OPEN`.
  - After: "Gifts drop in" counts to `DROP`.
  - From Christmas: "It's Christmas. Unwrap." with 00s.

### 4.2 Hero
- Two columns from 880px up (text left, deck right); stacked on phones.
- Background: radial red-brown glow `#2b1410` behind the deck.
- **Stamp:** "बोलना नहीं होता।" in Yatra One 20px red, 2.5px red border, radius 8px, rotated −3°.
- **Title:** "SECRET SANTA." on line 1 and "ZERO LEAKS." in red on line 2. Anton, uppercase, `clamp(46px, 8.2vw, 96px)`, line-height 1.05.
- **Sub (18px, exact copy):** "Broke Bois, Christmas '26. Get on the lineup, drop the needle once, and ship your gift on Amazon straight to whoever you pull."
- **Dig (14px muted, exact copy):** "Built after the Blinkit one got spoiled in under a day. Nobody sees the full list here, not even the guy who hits draw. You know who you are."
- **CTA changes with state:**
  - "Get on the lineup" with "N of 5 locked in"
  - "Finish your details"
  - "See the lineup" with "· draw opens 19 Dec, 6 PM" or "is open"
  - "See who you got" with "Needle's down. Order by Tue, 22 Dec."

### 4.3 The deck (playable turntable)
**Drawing:** SVG, viewBox 420×400.
- Plinth `#1b1917` (radius 26) and inner well `#121110`.
- Platter ring, and a black record (r 148) with 9 thin groove circles `#1d1c1b` and one soft highlight arc.
- **Label: original art.** Red circle `#ff3b2a` with a darker rim, drawn as HTML text so the Devanagari shapes correctly:
  - "BROKE BOIS" (Anton) above the spindle
  - a bone spindle dot with a red ring
  - "कंगाल लौंडे" (Yatra One, white) below the spindle
  - "Side A · Xmas '26" (tiny, bold) near the bottom

  Font sizes use container units (`cqw`) so the label scales with the deck.
- Tonearm: pivot top-right, red cartridge. It rests off the record (rotated −9°) and swings on (+9°) over 1.2s when playing.
- Small details: start button bottom-left, pitch slot bottom-right.

**Behaviour:**
- **Tap the record:** play or pause 11K. The audio eases in over 450ms (motor start) and brakes over 700ms. A tap means under 6px of movement and under 350ms.
- **Drag the record:** the record follows your finger around its centre. Angular speed becomes playback speed (33⅓ rpm equals 1×), clamped to ±4×.
  - Clockwise drag fast-forwards with the pitch rising.
  - Anticlockwise drag plays the audio in **reverse**, using a reversed copy of the buffer.
  - Holding still while pressed stops it, like a hand on the record.
  - Releasing spins back to 1× over 260ms if it was playing, or stops if paused.
- **Keyboard:** the record is focusable. Space or Enter plays/pauses; ← and → skip 5s.
- **Progress ring:** a thin bone arc around the label (does not rotate) showing position in the track.
- **Hint pill** under the record: "Tap to play · drag to scratch". It fades after the first touch.
- **Now-playing bar** under the deck: round red play/pause button, "11K · Seedhe Maut" / "On the Broke Bois deck", and "0:42 / 2:54".
- The track loops at the end.
- **Audio source:** `audio/11k.mp3`, same folder as the page. If the file is missing, the deck hides its bar and shows Spotify's official embed player for the track (`https://open.spotify.com/embed/track/5VlGcAql2cEaYqVOh1PVBw`).
- The record drifts slowly (about 0.12×) before audio loads, so the page never looks dead.
- `touch-action: none` applies on the record only, so the page still scrolls elsewhere.
- Implemented with Web Audio (AudioBufferSourceNode with playbackRate, plus a reversed buffer for backwards play), with short gain ramps so direction changes don't click.

### 4.4 Ticker
A full-width red band (`#ff3b2a`, dark text), scrolling left in a 38s loop. Items alternate Anton 19px and Yatra One 17px, separated by "✦":
- BROKE BOIS
- बोलना नहीं होता
- SECRET SANTA '26
- ORDER BY 22 DEC
- PREPAID ONLY, NO COD
- कंगाल लौंडे
- KRITHIN'S IN DUBAI, NO GIFT FOR HIM
- DON'T OPEN TILL MIDNIGHT
- DROP THE NEEDLE 19 DEC, 6 PM

### 4.5 Join / edit form (panel)
- **Kicker** "लाइनअप पे आजा", title **GET ON THE LINEUP** (or **EDIT MY DETAILS**).
- **Intro:** "Your address goes to your Santa only, encrypted on your phone before it leaves. Nobody else, Aisu included, can read it. Every field except the extras is needed before the draw can happen."
- **Name chips:** five chips, locked to the player's own identity. Under them: a paper-plane icon and "Krithin's in Dubai. Tax-free life, gift-free Christmas."

**Fields** (16px inputs, 46px min height, radius 12, dark `#0a0908`, red focus border):

| Field | Required | Rules |
|---|---|---|
| Name on the parcel | ✓ | |
| Phone for delivery | ✓ | 10–13 digits |
| Address (flat, building, street, area) | ✓ | 10+ chars |
| City | ✓ | |
| PIN code | ✓ | exactly 6 digits, not starting with 0 |
| Landmark ("so the delivery guy doesn't call five times") | | |
| Extras box (dashed): Google Maps pin | | must be https on google.* / goo.gl / g.co |
| Extras box: Photo (building gate, pin screenshot) | | shrunk in-browser to a JPEG of about 140 KB max |
| Drop hints | ✓ | 3+ chars |
| Hard no | | |
| Budget vote | ✓ | ₹500 / ₹1,000 / ₹2,000 / No cap |

- **Errors** are inline red and specific, e.g. "PIN code should be 6 digits."
- **Button:** "Lock me in" (or "Save changes"). Toast on success: "You're locked in."
- **Lock line:** "Saved to your own private space. After the draw it's sealed with a key only your Santa's browser holds."

### 4.6 Lobby (before the draw)
**Left, The lineup ("लाइनअप"):**
- Rows A1–A3 and B1–B2 hold the five players.
- B3 is Krithin, greyed out: "Out on tour in Dubai. One less gift, one less broke boi." with an "Away" pill.
- Status pills: **Locked in** (bone pill), **Half done** (red outline), **Not yet** (grey outline). The owner sees a "Remove" link on others.
- "you" tag in red next to your own name. "Edit my details" button.

**Right top, Drop the needle ("सुई गिरा"):**
- Two checklist rows with tick circles:
  - "Unlocks Sat, 19 Dec, 6:00 pm" / "It's past 6 PM on 19 Dec"
  - "Not joined: …" / "Details missing: …" / "All five are locked in"
- Button label changes with state: "Opens 19 Dec, 6 PM", then "Waiting on the bois", then "Draw the chain".
- The confirm dialog says: "All five go into one loop. It draws once and locks. Nobody, including you, will see the full list."

**Right bottom, Budget vote:** horizontal bars per option with counts. The leader's bar is red and its label bold. Line under it: "₹1,000 is winning. Stay near it." / "Tied right now. Someone break it."

### 4.7 After the draw: your match
**Giftee card (full red panel):**
- Kicker "तेरे ज़िम्मे", "Now playing · you're gifting", then the giftee's name in huge Anton. A half-visible record graphic sits in the top-right corner.
- **Address block** (near-black): "Ship to", then name, address, "Landmark: …", city + PIN, India, phone.
- **Buttons:** Copy address · Open their Maps pin (only if given) · Shop Amazon.in.
- Their photo (if any), then two tiles: Drop hints / Hard no.
- **Checklist** "Before you hit Place Order on Amazon":
  1. Add their address as a new delivery address. Don't send it to yours.
  2. Prepaid only. Cash on delivery means they pay for their own gift.
  3. Tick "This order contains a gift" so the price stays off the invoice. Leave the sender name blank.
  4. Check the delivery date says **24 Dec or earlier**.
- "Group budget: ₹1,000 · Order by Tue, 22 Dec, 11:59 pm".
- **Amazon's delivery date** (date input) + **Mark as ordered.** A date after 24 Dec is **refused**: "Sun, 27 Dec is after Christmas Eve. Cancel it and pick something that arrives by Thu, 24 Dec. Filter by Prime or "Get it by tomorrow"." Past dates are refused too.
- Once ordered: a toggle "Ordered · arriving Wed, 23 Dec. Tap to undo." The button becomes "Update date".
- **Anonymous note** input + Send (160 chars).
- Below that: the giftee's reply and "They got the parcel. Job done." once he marks it.
- Before Christmas: "You can unmask yourself from midnight on 25 Dec." After: toggle **Unmask yourself**.
- If the giftee hasn't opened the site since the draw: "Their address unlocks the moment they open this page once after the draw. Tell the group to check who they got. Don't say why."

**Your Santa card (dark):**
- Kicker "तेरा सांता", "Your Santa", then "? ? ?" in huge grey Anton (the real name in red once he unmasks after midnight).
- Status dot: "Nothing ordered yet." / "Ordered. Arriving Wed, 23 Dec."
- His note in a quote block.
- Toggle "Tap when the parcel arrives" (disabled until he's ordered), and a reply input "Reply to your Santa (anonymous)".
- "Got a parcel? Don't open it till midnight on the 25th."

**Your details card:** "Sealed and sent to your Santa. Change anything and it updates for them." + Edit my details.

### 4.8 The board ("स्टेटस") and the unmask wall ("पर्दाफ़ाश")
- **Board:**
  - Every player with Ordered/Not ordered and Got his/Waiting pills.
  - Big counters "3/5 ordered", "2/5 arrived".
  - Nudge line: "Still to order: X, Y. Deadline Tue, 22 Dec." After the deadline: "Past the deadline and still not ordered: X. Ek kaam diya tha."
  - It never shows who gifts whom.
- **Wall (from midnight on the 25th):** one row per player, "SAMANYU → BASU" for those who unmasked, "? ? ? → MASKED" for the rest.

### 4.9 How the set runs (four steps)
Four steps, each with a red date line: Get on the lineup (Before Sat, 19 Dec, 6 PM) · Drop the needle (From 19 Dec, 6 PM) · Ship it (Order by Tue, 22 Dec) · Unwrap (Fri, 25 Dec, 12 AM). Each step has a top rule, the first one red.

### 4.10 Footer
"Broke Bois · Secret Santa '26 · Only for the group." · "Order by 22 Dec · Arrives by 24 Dec · Unwrap 25 Dec, 12 AM" · "You're Basu on this phone · Switch boi".

## 5. Design system

```
--bg   #0d0c0b   page (near-black concrete)
--p    #181614   panels
--p2   #211e1b   dialogs
--ln   #35312c   lines, borders
--ink  #efe8dc   bone text
--mu   #a59d91   muted text
--red  #ff3b2a   the one accent (hover #ff5544, deep #b52418)
```
- **Fonts (Google Fonts):** **Anton** for display (all titles uppercase, line-height 1.05), **Archivo** 400/500/600/800 for body (16px, line-height 1.55), **Yatra One** for Devanagari kickers (red, 17px, above section titles).
- **Grain:** a fixed SVG fractal-noise overlay at 9% opacity over everything.
- **Shapes:** panels have radius 20px, 1px `--ln` border, 22px padding (30px from 700px up). Buttons are pills, 46px min height, 800 weight. Chips are 44px pills.
- **Section titles:** `clamp(30px, 4.5vw, 44px)` Anton uppercase.
- **Layout:** max width 1240px, 20px gutters. Lineup and draw columns split 1.25 : 1 from 900px up; match columns 1.4 : 1 from 960px up.
- **Motion:** tonearm swing 1.2s; ticker 38s loop; LED countdown ticks each second; all motion off under `prefers-reduced-motion` (the deck still works by hand).
- **Copy voice:** dry, Hinglish sprinkles, no exclamation marks, no emoji in the UI.
- **Nothing should look AI-made:** no sparkle icons, no gradients beyond the hero glow, no purple.

## 6. Data model

A document store. In the reference build Firestore is used through `adapter.js`; any store with documents at paths works.

| Path | Who writes | Content |
|---|---|---|
| `members/boi-<Name>` | that player (owner may delete or clear flags) | `{name, pub (ECDH P-256 public JWK), budget, ready, complete, joinedAt, ordered, received, gaveTo}` |
| `data/users/boi-<Name>/auth` | that player | sealed check value proving the code |
| `data/users/boi-<Name>/key` | that player | his ECDH private key, sealed |
| `data/users/boi-<Name>/profile` | that player | his address fields, sealed |
| `data/users/boi-<Name>/photo` | that player | his photo (JPEG data URL), sealed |
| `game/state` | drawer | `{status:"drawn", nonce, count, players:[ids sorted], at}`. Never the order. |
| `game/lock`, `locks/name-<Name>` | anyone | short leases so two people can't draw or claim a name at once |
| `boxes/boi-<Name>` | drawer | `{nonce, g, r}`: two ECIES-sealed messages to that player |
| `drops/<32 hex>_r` / `_p` | giftee | his address / photo, AES-GCM with the pair key |
| `drops/<32 hex>_g` | santa | `{ordered, eta, note, reveal, name?}`, AES-GCM with the pair key |
| `drops/<32 hex>_m` | giftee | `{received, reply}`, AES-GCM with the pair key |

- **Sealed** means AES-GCM with a key from PBKDF2-SHA256 (310,000 iterations) over the secret code, salted `bb-santa-26|<Name>`.

### The draw
1. The drawer's browser takes the lease and re-reads all members, then checks that all 5 are complete and the time is past 6 PM.
2. It shuffles with `crypto.getRandomValues` and makes **one loop** (each gives to the next). That means no self-gifting and no 2-person swaps.
3. For each pair it makes a random 256-bit pair key `P` and a random slot id `S`.
4. To the giver it seals `{to, name, P, S}` with his public key. To the receiver it seals `{P, S}` only, so the receiver never learns who his Santa is.
5. It writes the boxes, then `game/state`. The order is thrown away; it's never stored or shown.

### After the draw
- Each player's browser opens its box and publishes his address, encrypted with `P`, to `drops/S_r`. It does this on every visit, and again after any edit.
- The Santa reads it. Statuses and notes travel the same way.
- Nothing in the store ever shows who gifts whom.

## 7. Edge cases already handled
- Two people pressing Draw at once: a lease plus a re-check, so only one draw happens.
- Two people claiming the same name at once: a lease plus a re-read.
- Draw closed before 6 PM on the 19th, or with fewer than 5 complete.
- Giftee hasn't visited since the draw: the Santa sees the "unlocks the moment they open" message.
- Address edited after the draw: re-published to the Santa automatically.
- Forgotten code: owner uses "Reset his spot". The player sets a new code and fills details again. After the draw, the owner must also reset the draw.
- Delivery date after the 24th, or in the past: refused.
- "Parcel arrived" is disabled until the Santa has marked the order.
- The unmask toggle only appears from midnight; the name only shows to the giftee after midnight.
- The countdown and gates flip live at 6 PM on the 19th, at the deadline and at midnight on the 25th, without a reload.
- Phones: nothing overflows 360px. Dialogs scroll. Inputs are 16px so iOS doesn't zoom.
- Offline or slow: loading state with a 10s "Can't reach the lineup yet" message.
- All text from players is escaped. Links only render if they're https Google Maps links.

## 8. What to test before sending the link
See `tests/`: `server.py` + `mockfs.js` stand in for the database, `t6.py` plays the full game with 5 separate browsers, and `tdeck.py` tests the deck. On the real deployment, test by hand:
1. The site password blocks every path, including `/audio/11k.mp3`. A wrong password fails; the right one works on a phone.
2. The name + code dialog: short code, mismatched code and wrong code are all rejected. Reload keeps you in. A second phone with the right code shows your saved address and photo. "Switch boi" works.
3. The form: every validation message, photo upload from a phone camera, the Maps link check, the budget vote.
4. The draw: locked before 19 Dec 6 PM and while anyone's incomplete. With all 5 in and the time past, one tap gives all five a giftee in **one loop** (check by hand that nobody has himself and there's no A↔B swap).
5. Privacy: open the database console and confirm addresses, names-of-giftees and notes are all scrambled text.
6. The giftee card: address, Maps pin, photo, Copy address, the 24 Dec date rule, ordered/undo, the note.
7. The Santa card: order status and date, note, "Parcel arrived", reply. Check the board counters.
8. Time travel (temporarily set `DROP` to the past): unmask shows the Santa's name to his giftee, and the wall fills in.
9. Owner: Reset the draw, Remove, Reset his spot.
10. The deck on a real phone and a laptop: tap play/pause, drag forward (speeds ahead), drag back (plays backwards), let go (returns to normal), progress ring and time, keyboard controls, no page scroll while dragging the record, page still scrolls elsewhere.
11. Phone layout at 360–430px wide: nothing cut off or overflowing, in both portrait and landscape.
