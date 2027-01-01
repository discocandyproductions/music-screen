# Music Screen for Music Assistant

[Nederlands](README.nl.md)

A full screen now playing view for your TV or tablet: artist photos and logo, the cover with a
spinning CD, and lyrics that follow the music. You pick the music on your phone or tablet, as usual.

![Music Screen with made-up test music](docs/screen.png)

**This is a beta version.** It can still contain bugs. It works on a real Android tablet
and a real TV. The screen follows the language of the device: Dutch or English.

## What you need

- Music Assistant 2.12 or newer
- A tablet or TV with Android 6 or newer, a TV with Google Cast, or any device with a browser

## Installing

You need the plugin. The Android app is optional, and does nothing without the plugin.

### 1. The plugin

You need Music Assistant 2.12 or newer, or a beta of it.

1. Open the **Marketplace** in Music Assistant.
2. Enable the **community catalog**, if you have not done that before.
3. Search for **Music Screen** and add it.

Do you not see it yet? Choose **Check for changes** in the Marketplace.

### 2. The Android app, for tablet and TV (optional)

1. Open the [latest release](https://github.com/discocandyproductions/music-screen/releases/latest) on your tablet.
2. Under **Assets**, download the file that ends in `.apk`. You do not need the source code files.
3. Open the file and allow the installation once, because the app is not in the Play Store.
4. Open **Music Screen**. It finds Music Assistant by itself.

For a TV, send the same file to it with an app such as **Send files to TV**.

## Showing the screen

https://github.com/user-attachments/assets/5812a6d5-0a55-4b73-a7b4-8b652e790adb

Install the plugin first. Then pick **one** way. Which screen do you have?

| Your screen | What you use |
| --- | --- |
| Android tablet or Android TV | [The app](#android-tablet-or-android-tv-the-app) |
| iPad | [The home screen](#ipad-the-home-screen) |
| TV with Google Cast | [The TV button](#tv-with-google-cast-the-tv-button) |
| Computer or anything else | [The browser](#computer-or-anything-else-the-browser) |

### Android tablet or Android TV: the app

1. Install the [Android app](#2-the-android-app-for-tablet-and-tv-optional).
2. Open **Music Screen**.
3. Wait a few seconds. The app finds Music Assistant by itself and keeps the screen on.

### iPad: the home screen

There is no app for the iPad, and you do not need one.

1. In Music Assistant, open **Settings**, then **Plugins**, then **Music Screen**.
2. Under **Options** you see an address. It ends in `/screen`. Open it in **Safari** on the iPad, at
   home on the same network.
3. Tap the **Share** button and choose **Add to Home Screen**.
4. Open **Music Screen** from the home screen. It now opens without the bars of Safari.

**Keep the screen on:** on the iPad, open **Settings**, then **Display & Brightness**, then
**Auto-Lock**, and choose **Never**. This counts for the whole iPad, not only for Music Screen. Is the
choice greyed out? Turn off Low Power Mode first.

This has not been tested on a real iPad yet. Did you try it? Please tell us how it went.

### TV with Google Cast: the TV button

You do not install anything on the TV.

1. Play some music in Music Assistant.
2. Tap the cover at the bottom. The player now fills the screen.
3. Tap the TV button at the top.
4. Pick your TV. Choose the name that ends in **(Music Screen)**.

To stop, use the same menu.

### Computer or anything else: the browser

1. In Music Assistant, open **Settings**, then **Plugins**, then **Music Screen**.
2. Under **Options** you see an address. It ends in `/screen`.
3. Open that address in a browser on the screen you want to use, at home on the same network.
4. Double tap the screen for full screen.

Not every browser keeps the screen on. If yours does not, use the app.

## Settings

You find these in Music Assistant under **Settings**, **Plugins**, **Music Screen**. They apply to all
your screens.

| Setting | What it does |
| --- | --- |
| Player to show | By itself the screen follows the player that is playing. Or pick a fixed one. |
| View | **Normal**, **Sing along** or **Without lyrics**. |
| Calm picture | The CD stays still and lyrics appear without movement. For a slow tablet. |
| Ask for a secret code | Only screens with the code can open the page. |

The advanced settings hold how often the CD rolls over the cover and how long a photo stays.

**Sing along** shows four calm lines of lyrics instead of the cover, with the current line in colour.
Three dots count down before the singing starts. A track without
[timed lyrics](docs/images-and-lyrics.md#lyrics) shows the cover as usual.

**Updating:** Music Assistant looks for updates once a day. Do you want a new version right away? Open
the menu of the **Marketplace** and choose **Check for changes**. Open screens load it by themselves.

## Your own images and lyrics

You do not have to do anything: Music Assistant looks up missing images and lyrics online. Do you have
your own files next to your music? Then the screen shows those first.
[See the names and folders](docs/images-and-lyrics.md).

## Good to know

- Anyone on your home network can open the page and see what is playing. No login is needed.
- The page is read-only: nobody can control or change anything with it.
- Requests from outside your network are refused. Behind a reverse proxy this depends on your
  proxy, see below.
- Casting goes through DashCast, a public Cast app of a third party. It is told the local address of
  the page.

### Can Music Assistant be reached from the internet?

Then turn on **Ask for a secret code** in the settings of the plugin. **Without it, the page can be open
to everyone on the internet**, depending on your reverse proxy. They can then see what is playing, but
cannot control anything. [Read how it works and how to check your proxy](docs/internet.md).

## Development

The page is built from two files in `bron`. Run `python scripts/bouw_pagina.py` after a change and
never edit `music_screen/pagina.html` by hand. Comments in the code are in Dutch.

Large parts of the code were written with the help of Claude, an AI model.

## Licence

See [LICENSE](LICENSE).
