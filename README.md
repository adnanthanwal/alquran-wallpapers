# alquran-wallpapers
Daily Instagram posts for the Al-Quran (Kanzul-Iman) app (account alquran_kanzuliman).

Every day 8 PM IST (14:30 UTC): `src/make_media.py` draws 5 couplets of Ala Hazrat (public domain) + 1 app card
(carousel, 1080x1350) and a silent 22 s reel (1080x1920); `src/publish.py` posts them with `caption.txt`.

- Secrets needed: `IG_USER_ID`, `IG_TOKEN` (never put them in a file or in chat).
- Variable `AUTOPOST` = `true` turns on the daily 8 PM posting. Without it the schedule only makes the pictures.
- Manual run: Actions > daily-instagram > Run workflow (post = false makes pictures only).
- Fonts: Noto Nastaliq Urdu and Montserrat (OFL licences in `fonts/`).
