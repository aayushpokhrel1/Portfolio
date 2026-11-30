# Aayush Pokhrel: Portfolio

This repository contains a portfolio site for Aayush Pokhrel.

Summary
- Static site built with plain HTML, CSS, and JavaScript. No build step or package manager configuration is required.
- Four hand-authored pages (`index.html`, `experience.html`, `work.html`, `notes.html`) over one shared stylesheet and one shared script. Project structure, below, says what each page holds.

Tech stack
- HTML, CSS, JavaScript

Quick preview (recommended)
- Open index.html directly in your browser: double-click index.html in the repo root.
- Or run a simple local HTTP server (recommended to avoid CORS / asset path issues):
  - Python 3 (PowerShell / terminal):
    ```powershell
    python -m http.server 8080
    ```
  - Node (if you have npm installed):
    ```powershell
    npx http-server . -p 8080
    ```
  Then visit http://localhost:8080 in your browser.

Editing / Development
- Files to edit:
  - index.html, experience.html, work.html, notes.html: page markup
  - styles.css, site.js: shared by all four pages, one copy on purpose
  - assets/: images, favicon, and resume PDF
- After editing any page or styles.css, run `python scripts/check_shape.py`. It enforces the
  entry, card and log shapes, checks every tag is closed and every internal anchor resolves,
  catches em and en dashes, fails if this file or CLAUDE.md states a page count that is not the
  real one, and holds DESIGN.md's two floors (muted text at 4.5:1 on the darker paper, no text
  under 11px). On a clean run it prints each page's word count.
- For live-reload during edits, use the "Live Server" VS Code extension or any static server with watch capability.

Deployment
- GitHub Pages: push to main. Pages serves the repo root, so index.html, experience.html, work.html and notes.html are served as files. The site lives under the /Portfolio/ subpath, which is why every path in the markup is relative.
- Netlify/Vercel: drag-and-drop the site folder or connect the repository; no build command is needed because this is a static site.

Project structure
- index.html: the landing page. The hero's claim, a compressed about and experience, 10 project cards, the 16 field log titles, contact
- experience.html: all six roles in full, what the UDRI research turned into, and education
- work.html: the 8 full project entries and the 2 compact "Also" entries
- notes.html: the 16 field logs in full
- styles.css, site.js: all CSS and all JS, shared by the four pages
- DESIGN.md: the visual system (palette, type, components, motion tokens)
- scripts/check_shape.py: the shape checker; run it after editing a page
- docs/superpowers/specs/ and plans/: the design of a change, written before building it, and its task plan
- chess/index.html: a redirect to the Chess Coach Worker, for LinkedIn, which refuses *.workers.dev links
- assets/: project screenshots, favicon, Open Graph image, and resume PDF (Pokhrel_Aayush_Resume_2026.pdf)
- CLAUDE.md: where things are written down, and the conventions for updating them
- LICENSE: MIT
- .gitignore: ignored files
- README.md: this file

Notes
- If you later add a framework (React, Next.js, Vite, etc.), add a package.json and update these instructions.

Author
- Aayush Pokhrel, https://github.com/aayushpokhrel1

License
- This repository is licensed under the MIT License. See the LICENSE file for full terms.
- SPDX: MIT
