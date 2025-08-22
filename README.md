# GitShop (Flask)

A minimal full‑stack Flask e‑commerce starter with products, cart, and checkout.

## Run locally

```bash
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
export PUBLIC_HOST=0.0.0.0  # or your public IP/domain
python app.py  # serves on 0.0.0.0:5000
```

## Jenkins (CI/CD) – Step by Step

1. **Push this repo to GitHub.**

2. **On your Jenkins server:**
   - Install plugins: *Pipeline*, *Git*, *SSH Agent*, *JUnit*, (optional *Blue Ocean*).
   - Add credentials:
     - **Kind:** SSH Username with private key. **ID:** `GITSHOP_SSH`. **Username:** `ubuntu` (or your user). Paste the private key that can SSH to your deploy server.
   - Ensure Jenkins has Python 3 available.

3. **Create a Pipeline job:**
   - *Definition:* Pipeline script from SCM.
   - *SCM:* Git. Paste your GitHub repo URL.
   - *Branch specifier:* `*/main` (or your branch).

4. **Server preparation (first time only):**
   - Create the app directory: `sudo mkdir -p /opt/gitshop && sudo chown -R ubuntu:ubuntu /opt/gitshop`
   - Open security group/firewall for TCP **5000** if you want to access directly.
   - If using Nginx (optional), place `deploy/nginx/gitshop.conf` into `/etc/nginx/sites-available/` and symlink to `sites-enabled`, then `sudo systemctl restart nginx`.

5. **Run the Jenkins job.**
   - Stages: *Checkout → Setup venv → Install Deps → Unit Tests → Archive → Deploy*.
   - On deploy: code is rsynced to `/opt/gitshop`, a virtualenv is created, deps installed, and a **systemd** service called `gitshop` is (re)started via **gunicorn** on `0.0.0.0:5000`.

6. **Logins & Logs**
   - Health endpoint: `http://YOUR_SERVER:5000/health`
   - Systemd logs: `sudo journalctl -u gitshop -f`

## Environment

- `PUBLIC_HOST` – default `0.0.0.0`. Set to your server's public IP or DNS to bind explicitly.
- `SECRET_KEY` – set a strong value in production (systemd unit already includes an env slot).

## Tests

```bash
. venv/bin/activate
pytest -q --junitxml=reports/pytest.xml
```
