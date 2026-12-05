# house_financial_model
A financial model of the buy-vs-rent tradeoffs, served at https://housingmodel.spenseranderson.com.

## Building & Deploying

The app is bundled into a single self-contained `index.html` (embedding `rent_vs_buy.py` and `docs/explanations/*.md`).

- **Build locally:**
  ```bash
  python3 build.py
  ```
- **Build and deploy to the VPS:**
  ```bash
  ./deploy.sh
  ```
  This runs `python3 build.py` and installs `index.html` into `/var/www/housingmodel/index.html`, which Caddy serves over HTTPS for `housingmodel.spenseranderson.com` (configured in `/etc/caddy/sites/housingmodel.caddy`, imported by `/etc/caddy/Caddyfile`).

