# Northern Housing & Regeneration: members-only website

Published with GitHub Pages. The whole site is encrypted (AES-256-GCM, key derived
from the members' password with PBKDF2) and only decrypts in the visitor's browser
after they enter the password on the "Members only" screen. This repository holds
only the encrypted build (`site.bin`), so the content cannot be read here without the password.

- `index.html` – the Members only sign-in screen (built from `gate.html`)
- `site.bin` – the encrypted site
- `build.py` – rebuilds both from the private source (`index.src.html` + `img/`, kept outside this repo)

Enquiries from the contact form are delivered by FormSubmit to the company inbox.
