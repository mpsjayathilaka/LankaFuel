# LankaFuel + EV — Sri Lanka Fuel & Charging Map

Mobile-first installable PWA (Progressive Web App) containing:
- **997 Fuel Sheds** across Sri Lanka (OpenStreetMap 2026-12-20 snapshot)
- **67 EV Charging Stations** (`⚡ EV Charge`)
- **No Login / No Gmail required**
- **+ Add Shed / EV** button to mark missing stations on the map
- **My Fuel Pass QR Vault** (save QR screenshots locally on phone + links to `fuelpass.gov.lk` + SMS balance helper)
- **December 2026 official prices** (Ceypetco, Lanka IOC, Sinopec) + Fill-Up Calculator + 2026 trend chart

## GitHub Pages හි Live කරන හැටි (Simple Steps)

1. GitHub එකේ අලුත් repository එකක් හදන්න (උදා: `lankafuel`, **Public**).
2. මේ ZIP එකේ ඇතුළේ තියෙන files ඔක්කොම (`index.html`, `manifest.json`, `sw.js`, `prices.json`, `.github/`) **Upload files** හරහා `main` branch එකට upload කරලා **Commit** කරන්න.
3. Repo **Settings → Pages → Source** එකට ගිහින් **GitHub Actions** තෝරන්න.
4. විනාඩි 1–2කින් ඔයාගේ app එක `https://<your-username>.github.io/lankafuel/` එකේ live වෙනවා!
5. Phone එකෙන් Chrome/Safari වලින් ඒ link එක open කළාම **Real GPS (`Near Me`)** වැඩ කරනවා, **Add to Home Screen** එබුවම real mobile app එකක් වගේම install වෙනවා.
