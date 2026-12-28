# Music Screen for Music Assistant

[Nederlands](README.nl.md)

A full screen now playing view for your TV or tablet: artist photos and logo, the cover with a
spinning CD, and lyrics that follow the music. You pick the music on your phone or tablet, as usual.

![Music Screen with made-up test music](docs/screen.png)

**This is an early test version.** The plugin and the app work on a real Android tablet. It has also
been shown on a real TV. The screen follows the language of the device: Dutch or English.

## What you need

- Music Assistant 2.12 or newer
- A tablet or TV with Android 6 or newer, a TV with Google Cast, or any device with a browser

## Installing

You need the plugin. The Android app is optional, and does nothing without the plugin.

### 1. The plugin

The plugin is not in the community catalog yet. Until then it only runs in the separate
**Music Assistant DEV SERVER** app for Home Assistant, which is meant for testing:

1. Install **Music Assistant DEV SERVER** in Home Assistant. Do not start it yet.
2. Open its configuration, enter `discocandyproductions/music-screen` at **Provider repository**
   and save.
3. Stop your regular Music Assistant. Both use the same ports, so they cannot run together.
4. Start the DEV SERVER. It has its own, empty library, so add your music and players there.
5. Add the plugin **Music Screen** in the settings.

To go back, stop the DEV SERVER and start your regular Music Assistant again.

### 2. The Android app, for tablet and TV (optional)

1. Open the [latest release](https://github.com/discocandyproductions/music-screen/releases/latest) on your tablet.
2. Under **Assets**, download the file that ends in `.apk`. You do not need the source code files.
3. Open the file and allow the installation once, because the app is not in the Play Store.
4. Open **Music Screen**. It finds Music Assistant by itself.

For a TV, send the same file to it with an app such as **Send files to TV**.

## Showing the screen

- **Browser:** open the address shown in the settings of the plugin. It ends in `/screen`.
- **Google Cast TV:** open the full screen player in Music Assistant, tap the TV icon and pick your
  TV. The name ends in **(Music Screen)**.
- **Android app, for tablet and TV:** finds Music Assistant by itself, keeps the screen on and shows
  the same page. The source is in `android-app`.

The screen follows the player that is playing. You can pick a fixed player in the settings.

## Good to know

- Anyone on your home network can open the page and see what is playing. No login is needed.
- The page is read-only: nobody can control or change anything with it.
- Requests from outside your network are refused.
- Casting goes through DashCast, a public Cast app of a third party. It is told the local address of
  the page.

## Development

The page is built from two files in `bron`. Run `python scripts/bouw_pagina.py` after a change and
never edit `music_screen/pagina.html` by hand. Comments in the code are in Dutch.

Large parts of the code were written with the help of Claude, an AI model.

## Licence

See [LICENSE](LICENSE).
