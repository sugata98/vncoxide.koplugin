# Kobo Articles

This fork builds on [VNCoxide](https://github.com/KopiasCsaba/vncoxide.koplugin) at `866b057`. It includes resize and refresh work from an existing customized plugin plus fixes for reading interactive HTML on a Kobo Libra Colour.

## Install

1. Back up your current plugin and settings. Download [this fork’s main branch](https://github.com/sugata98/vncoxide.koplugin/archive/refs/heads/main.zip) and extract it. Rename the extracted directory to `vncoxide.koplugin`. Put it under `.adds/koreader/plugins/` with `main.lua` directly inside the plugin directory.
2. Restart KOReader and open **More tools → VNC viewer**. Name the profile **Kobo Articles** exactly. For a normal VNC server, use its IP and port. For the optional paired Mac bridge, follow the instructions below.
3. Try Hybrid touch input with 150 remote pixels per wheel step and Page Up/Down keys. Tap the article to focus it. Test a swipe, both page buttons, rotation, then sleep and wake.

The viewer requests the screen dimensions when the server supports ExtendedDesktopSize. It avoids repeating a refused size request. These protocol changes apply across profiles. Kobo Articles also releases stale input, reconnects after sleep, retries selected connection failures and repaints on initial attachment and resize.

## E Ink refresh

Open **⋯ → Scroll refresh**. A page key counts as four wheel steps. Short swipes accumulate. The timer waits one second after the last scroll and respects the minimum interval below. Animation frames alone do not reset or trigger the timer.

| Mode | Wheel steps | Minimum interval |
| --- | ---: | ---: |
| Frequent | 2 | 3 seconds |
| Balanced (default) | 4 | 6 seconds |
| Light | 8 | 12 seconds |
| Manual | Off | On demand |

**Black and white cycle** paints black, then white, then the article, waiting for the display between passes. Input may pause briefly. Turn it off for a single full refresh. **Clear ghosting now** runs one cycle even in Manual mode. **Refresh** also requests a new framebuffer from the server.

## Optional macOS Firefox setup

This example assumes a trusted home network, Wi-Fi on `en0`, subnet `192.168.1.0/24`, router `192.168.1.1`, and a KOReader build with LuaSocket and `./libs/libcrypto.so.57`. The broadcast address and network checks are specific to that layout. The pairing check does not encrypt VNC traffic. Keep the service off public networks.

1. In `tools/kobo`, create an `articles` directory for local HTML. Set the environment variable `VNC_PASSWORD` for the current shell and run `docker compose up -d`. This example uses a fresh Firefox profile and needs free loopback ports 5801 and 15901. Skip this step if your existing server already provides these ports.
2. Open [the local viewer](http://127.0.0.1:5801/) and browse to `file:///articles/`. Firefox targets 30 FPS with normal GIF looping. The VNC cap defaults to 8 FPS. To try 4, run `KOBO_FPS=4 docker compose up -d` after saving work. This recreates the container.
3. In the same directory, generate a pairing key once with `(umask 077 && set -C && openssl rand 32 > pair.key)`. Copy that binary file over USB to `.adds/koreader/settings/kobo-articles.key`. Keep both copies private. Save the router’s hardware address exactly as shown by `arp -n 192.168.1.1` in a file called `gateway` beside the bridge, with only the address on one line.
4. Run `python3 bridge.py` with Python 3.10 or newer and keep it running. The bridge checks the Wi-Fi address and router before listening on UDP and TCP port 5901. In the Kobo Articles profile enter the Mac’s LocalHostName from `scutil --get LocalHostName` followed by `.local`, port 5901 and the VNC password. This combination selects paired discovery. It tries mDNS and falls back to broadcast and the last successful address.

## Tests

Run from the repository root with LuaJIT and Python with Lupa installed.

```sh
luajit tests/kobo_refresh.lua
python3 tests/kobo_regression.py
```

These are simulations. Check actual ghosting and touch response on the device. The upstream `make test` target requires a separate KOReader runtime.
