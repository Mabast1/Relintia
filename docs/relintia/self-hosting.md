# Run Relintia on your own server

One Linux server runs the whole Relintia backend and serves the app at
`https://app.relintia.com`. You sign in with a code emailed from
`noreply@relintia.com`. Cloudflare keeps the server private to the people you
allow.

How it works:

- The server runs the repository's stack (`just run_local`): Postgres, Redis,
  Kafka, OpenSearch, FusionAuth (sign-in), S3-compatible storage, and every
  Rust service, all in Docker.
- Its proxy serves the app and every backend route on one origin
  (`/auth`, `/dss`, `/sync`, ...). The web app's hosted URLs point there
  (`BRAND.backend.origin` in `packages/brand/src/index.ts`).
- Login codes and app emails go out through your email provider's SMTP
  (`SMTP_*` settings below) instead of the stack's test inbox.
- Cloudflare Tunnel publishes the server without opening ports, and
  Cloudflare Access lets only your allowed emails reach it.

Keep Cloudflare Access on. The stack is built for development: it uses fixed
test secrets and keeps a test inbox at `/mailpit/`, so it must not be open to
the public internet.

## Accounts to create

1. **Server.** A Linux VM with Ubuntu 24.04, 8 vCPUs, 32 GB of memory and a
   200 GB disk, from any cloud (Hetzner, DigitalOcean, AWS, ...). The first
   build compiles every service and needs the memory. Note its IP address.
2. **Cloudflare** (free plan). Add `relintia.com` as a site and switch the
   domain's nameservers to the two Cloudflare gives you, at your registrar.
3. **Resend** (free plan), or any provider with SMTP. Add `relintia.com` as a
   domain, add the DNS records it shows in Cloudflare, wait for "Verified",
   then create an API key with sending access.

## Set up the server

Run these over SSH (`ssh root@<server-ip>`), one at a time.

1. Install Nix:

   ```bash
   sh <(curl -L https://nixos.org/nix/install) --daemon
   ```

2. Turn on flakes, then log out and back in:

   ```bash
   mkdir -p ~/.config/nix && echo "experimental-features = nix-command flakes" >> ~/.config/nix/nix.conf
   ```

3. Get the code:

   ```bash
   git clone https://github.com/Mabast1/Relintia.git && cd Relintia
   ```

4. Enter the dev shell (the first run downloads the toolchain):

   ```bash
   nix develop
   ```

5. Write the email settings to `relintia.env` (replace `re_xxx` with the Resend
   API key). Do this before the first start: the sign-in service reads them
   only when its database is created.

   ```bash
   cat > relintia.env <<'EOF'
   SMTP_HOST=smtp.resend.com
   SMTP_PORT=465
   SMTP_TLS=tls
   SMTP_USERNAME=resend
   SMTP_PASSWORD=re_xxx
   SENDER_BASE_ADDRESS=relintia.com
   EOF
   ```

6. Check the machine:

   ```bash
   just doctor-local
   ```

7. Start Relintia. The first start builds everything and can take an hour;
   later starts take minutes and keep your data.

   ```bash
   just run_local --no-doppler --static-frontend --traces off --detach --env-file ./relintia.env
   ```

8. Check it is ready (`phase` should be `ready`):

   ```bash
   just run_local status --json
   ```

The app now answers on the server at `https://localhost:8090/app/`.

After a server reboot, run step 7 again from the `Relintia` folder inside
`nix develop`. It keeps your data. To change the email settings later, add
`--fresh` once; that deletes all data.

## Publish it at app.relintia.com

In the [Cloudflare dashboard](https://one.dash.cloudflare.com/), Zero Trust:

1. **Networks > Tunnels > Create a tunnel**, type Cloudflared, name it
   `relintia`.
2. Pick Debian, copy the install command it shows, and run it on the server.
   The tunnel shows "Healthy".
3. Add a public hostname: subdomain `app`, domain `relintia.com`, service type
   `HTTPS`, URL `localhost:8090`. Under Additional settings > TLS, turn on
   **No TLS Verify** (the stack uses its own development certificate).
4. **Access > Applications > Add an application > Self-hosted**, domain
   `app.relintia.com`. Add a policy: Action Allow, Include Emails, your email
   address.

Open `https://app.relintia.com/app/`, pass the Cloudflare check, enter your
email, and type the code Relintia emails you.

## Use the Mac app with this server

`bun run dev` in `apps/web` now talks to `https://app.relintia.com` through its
dev proxy. Cloudflare Access blocks requests that are not signed in, so keep
using the server's own page until Access has a service token or a bypass for
your IP.

## Not done yet

- **Google sign-in.** It needs a Google Cloud OAuth client and the sign-in
  service (FusionAuth) published on its own hostname. Email codes work
  without it.
- **Microsoft, GitHub, Stripe, AI models.** Each needs its own keys in
  `relintia.env`; see "Integration Secrets" in
  [running locally](../development/running-locally.md#integration-secrets).
- **Backups.** Data lives in Docker volumes on the server. Use your cloud's
  disk snapshots.
