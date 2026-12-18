# Broke Bois Secret Santa

Private Secret Santa site for 5 friends ("Broke Bois"), styled like a Delhi hip-hop record booth with a scratchable vinyl that plays 11K. Each player joins with his name and a secret code and adds an encrypted delivery address. A 5-person gifting chain is drawn on 19 Dec, 6 PM IST. Each player sees only his giftee's address, logs his Amazon order (must arrive by 24 Dec), and can unmask on Christmas.

## Where things are

| Path | What |
|---|---|
| `SPEC.md` | **Start here.** Every screen, state, text, colour, font, size, animation, data path, encryption step, edge case and the test checklist. |
| `site/index.html` | The complete working site: design, game logic, encryption, and the scratchable deck (script block near the end). |
| `site/adapter.js` | The name + secret-code entry screen, and the small database layer the page talks to (`db.doc/collection` with `get/set/update/delete/onSnapshot/acquire`). Built on Firestore here; swap it for any document store. |
| `site/firebase-config.js` | Config the adapter reads: player names, owner name, Firestore keys. |
| `site/firestore.rules` | Database rules: open, but only to the paths the game uses. |
| `site/audio/` | Where `11k.mp3` goes on the **private** deployment. The song is not in this repo and must never be committed here. |
| `claude-artifact/index.html` | The same site as it ran inside Claude (uses Claude's built-in storage). Same design; it shows the original look if anything's unclear. |
| `screenshots/` | `site_*` are the standalone site (name screen, deck, match). `flow_*` are every step of a game from lobby to Christmas unmask, desktop and phone. |
| `tests/` | `server.py` + `mockfs.js` stand in for the database. `t6.py` plays a full 5-browser game. `tdeck.py` tests play, pause and scratching. |

## Rules that must hold
- One group password in front of the whole site, including the MP3.
- Nobody (drawer, owner, database admin) can ever see the full chain. Only each Santa sees his own giftee.
- The draw unlocks at 19 Dec 2026, 6 PM IST, and only with all 5 players' details complete.
- Delivery dates after 24 Dec are refused.
