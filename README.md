# VNCoxide for Kobo Articles

Read interactive HTML articles, including Claude artifacts, on a Kobo Libra Colour. Your computer runs the browser. [KOReader](https://koreader.rocks) displays it over VNC and sends back taps, swipes and page-button presses.

**[Download the installable plugin ZIP · v1.0.0-kobo.1](https://github.com/sugata98/vncoxide.koplugin/releases/download/v1.0.0-kobo.1/vncoxide.koplugin-1.0.0-kobo.1.zip)** · [Release notes and checksum](https://github.com/sugata98/vncoxide.koplugin/releases/tag/v1.0.0-kobo.1) · [Setup guide](KOBO.md)

This fork builds on [VNCoxide by Kopiás Csaba](https://github.com/KopiasCsaba/vncoxide.koplugin). It focuses on keeping the article readable after scrolling, rotating the Kobo or waking it from sleep.

## Install in four steps

You need KOReader on the Kobo and a reachable VNC server on a trusted network. If you already have a server, you can skip the Mac and Docker setup.

1. Download the **installable plugin ZIP** above. Exit KOReader and connect the Kobo over USB.
2. Back up any existing `vncoxide.koplugin` folder outside the plugins directory. Extract the ZIP into `.adds/koreader/plugins/`. Check that `.adds/koreader/plugins/vncoxide.koplugin/main.lua` exists.
3. Eject the Kobo, restart KOReader and open **More tools → VNC viewer → New connection**.
4. Name the profile **Kobo Articles** exactly to enable the reading features. Enter the VNC host, port and password, then connect.

For a first read, try **Hybrid** mode with 150 remote pixels per wheel step. Tap text to focus the article, drag to scroll and use the page buttons for longer jumps. Swipe down from the top edge to reveal the toolbar.

## What changed from upstream?

The comparison uses [upstream commit 866b057](https://github.com/KopiasCsaba/vncoxide.koplugin/tree/866b057). The fork retains the original touch modes, keyboard, scaling, compression controls and benchmark.

| Feature | Original VNCoxide | Kobo Articles fork |
| --- | --- | --- |
| Portrait and landscape | Rotates the viewer and can follow the remote screen’s orientation | Also asks a compatible server to resize its desktop to the Kobo. Stops repeating a rejected size request. |
| Touch after rotation | Recalculates the viewer layout and touch zones | Also releases held keys and pointer actions, then repaints the resized article. |
| Sleep and wake | Automatically reconnects after a connection drops | Closes the reading connection on suspend and starts a fresh connection on wake, even if the old session still looked connected. |
| First page | Displays incoming framebuffer updates | Waits for actual pixels before treating the first frame as ready. Retries the repaint so an empty update is less likely to leave a blank page. |
| Wi-Fi recovery | Waits for Wi-Fi and uses TCP keepalive | Checks the network lease when available, probes sooner and can renew Wi-Fi once after a connection timeout. |
| Changing Mac IP address | Connects to the saved host and port | With the optional paired bridge, tries mDNS, local broadcast and the last successful address. |
| Ghosting after scrolling | Offers a manual full refresh | Groups scroll input and schedules cleanup after a pause. A looping animation cannot keep postponing it. |
| Refresh controls | **Refresh** requests a fresh picture from the server | Adds four timing modes, a black-and-white cycle and **Clear ghosting now** for a local redraw. |
| Browser setup | Works with an existing VNC desktop and includes Linux screen tools | Adds an optional Docker Firefox example with animation and GIF playback enabled, plus a macOS bridge. |

Desktop resize requests apply across profiles and require **ExtendedDesktopSize** support on the VNC server. The wake, first-frame, Wi-Fi recovery and scroll controls above use the **Kobo Articles** profile.

## Reduce ghosting without flashing on every swipe

Open **⋯ → Scroll refresh**. Start with **Balanced**. Small swipes accumulate, and a Page Up or Page Down key counts as four wheel steps. Once the threshold is reached, the viewer waits for one second without scrolling and respects the minimum interval below.

| Mode | Wheel steps | Minimum interval between automatic cleanups |
| --- | ---: | --- |
| Frequent | 2 | 3 seconds |
| Balanced (default) | 4 | 6 seconds |
| Light | 8 | 12 seconds |
| Manual | Off | On demand only |

**Black and white cycle** paints black, then white, then the article. It can pause input briefly. Turn it off for a single full refresh. If old text is still visible, choose **⋯ → Clear ghosting now** for one complete cycle. If part of the remote page is missing, use **⋯ → Refresh** to fetch a fresh picture.

## Optional Firefox and Mac setup

The [companion files](tools/kobo/) are separate from the plugin ZIP. Follow the [Mac setup and pairing guide](KOBO.md#optional-macos-firefox-setup) to run Firefox in Docker and let the Kobo find it when its IP changes.

- **Firefox** targets 30 FPS, allows animations and respects each GIF’s loop count. The example caps VNC at 8 FPS. Set `KOBO_FPS=4` for a lower cap. These settings do not guarantee a particular E Ink refresh rate.
- **Paired discovery** uses the Mac’s `.local` hostname and port `5901`. It requires a shared pairing key and a running bridge. The example assumes macOS Wi-Fi on `en0`, subnet `192.168.1.0/24`, gateway `192.168.1.1` and the KOReader libraries listed in the guide.
- **Other devices and networks** can use a reachable VNC server directly by IP. This fork was developed on a Kobo Libra Colour. Display timing, rotation and sleep behaviour on other readers remain unverified.

## Original VNCoxide features

![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue)

Pure Lua and LuaJIT FFI, using the libraries shipped with KOReader. No compilation is required. Works with standard VNC servers (x11vnc, TigerVNC, TightVNC, …).

<a href="https://youtu.be/vbbjLrvFx6k"><img src="docs/assets/video_thumbnail.jpg" alt="VNCoxide feature tour on YouTube" width="560"></a>

▶ **[Watch the feature tour on YouTube](https://youtu.be/vbbjLrvFx6k)** (4.5 min)


### Highlights

1. **Built for e-ink.** A fast rendering path that keeps typing and paging responsive on modest
   hardware, *sharp* or *smooth* scaling, contrast and inversion for any desktop theme.
2. **Tuned to your network.** Quality presets, per-connection colour depth, Tight/JPEG and
   compression, and a built-in benchmark that measures which combination is fastest for you.
3. **Three pointer modes:** *Touch* (click where you tap), *Mouse* (trackpad-style pointer) and
   *Hybrid* (drag scrolls, tap clicks). Pinch to zoom, two fingers to pan, long press for right click
   and drag.
4. **Full keyboard access.** A modifier strip above the on-screen keyboard, a Send keys panel for
   shortcuts, function keys and Ctrl+Alt+Del, and physical keyboard support.
5. **A floating toolbar** you can move, collapse and configure.
6. **Set up once.** Saved connections, auto-connect at KOReader start, automatic reconnect, sessions
   that stay alive while you read a book, orientation that follows the remote screen.

## Documentation

| Document | For |
| --- | --- |
| [Kobo Articles guide](KOBO.md) | Reading profile, refresh controls, optional Mac bridge and [fork tests](KOBO.md#tests). |
| [User Guide](docs/USER_GUIDE.md) | Concepts, picture tuning, the benchmark, troubleshooting. |
| [Screen tools](tools/screen-tools/README.md) | Giving the reader its own virtual monitor (recommended). |
| [NOTES.txt](NOTES.txt) | Architecture, internals, tests: for reading or changing the code. |
| **⋯ ▸ Help** in the viewer | A complete reference of gestures, buttons and menus, on the device. |

## Optional Linux virtual monitor

![extra_screen.gif](docs/assets/extra_screen.gif)

Mirroring a large desktop on a small, differently shaped panel means panning around tiny text. The
[screen tools](tools/screen-tools/README.md) (Linux/Xorg) instead add a **virtual monitor sized for
your reader** and serve only that over VNC: drag a window onto it and it appears on the reader,
fullscreen apps fill the panel exactly, and your other monitors stay private. Profiles for 28
common e-readers are included, each with a `_halfsize` variant that makes applications twice as
large and comfortable to read.

## Security

VNC is unencrypted and VNC Authentication is a weak, DES-based scheme. Passwords are stored in clear
text in KOReader's `settings/vncoxide.lua`, as KOReader does for OPDS and sync credentials. Use a
trusted network, or tunnel through SSH or WireGuard. Never expose a VNC server to the internet.

## Contributing

Bug reports and patches are welcome. Two headless suites cover the code: `tests/proto_smoke.lua`
(protocol stack against a mock RFB server) and `tests/ui_smoke.lua` (dialogs and viewer on
KOReader's real widget stack). How to run them, the architecture and what has been verified are in
[NOTES.txt](NOTES.txt).

## Support the original developer

VNCoxide is free and open source. If it is useful to you, sponsoring helps keep it maintained and
moving forward. These links support Kopiás Csaba.

[![GitHub Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-%E2%9D%A4-db61a2?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/KopiasCsaba)
[![Liberapay](https://img.shields.io/badge/Liberapay-Donate-F6C915?logo=liberapay&logoColor=black)](https://liberapay.com/KCsaba/donate)
[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-Support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/kcsaba)
[![One-time support](https://img.shields.io/badge/One--time-Support-635BFF?logo=stripe&logoColor=white)](https://buy.stripe.com/00wbJ179Q3lD4eB0U31sQ00)
[![Monthly support](https://img.shields.io/badge/Monthly-Support-635BFF?logo=stripe&logoColor=white)](https://buy.stripe.com/5kQbJ19hYf4l26tauD1sQ01)

## Credits

VNCoxide began as a fork of [vnc.koplugin](https://github.com/hwhw/vnc.koplugin) by Hans-Werner
Hilse, a promising proof of concept, and has since been substantially rewritten. The interface draws
inspiration from [RustDesk](https://rustdesk.com/); the projects share no code.

## License

Copyright © 2026 Kopiás Csaba.
Portions copyright © 2026 Hans-Werner Hilse (the original
[vnc.koplugin](https://github.com/hwhw/vnc.koplugin)), modified by Kopiás Csaba since 2026-11-06.

Licensed under the **GNU Affero General Public License v3.0**, like the original; see
[`LICENSE`](LICENSE). Source: <https://github.com/KopiasCsaba/vncoxide.koplugin>.
Provided **without warranty** of any kind.
