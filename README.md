# Music Screen for Music Assistant

[Nederlands](README.nl.md)

A full screen now playing view for your TV or tablet: artist photos and logo, the cover with a
spinning CD, and lyrics that follow the music. You pick the music on your phone or tablet, as usual.

![Music Screen with made-up test music](docs/screen.png)

**This is a beta version.** It can still contain bugs. The plugin and the app work on a real Android tablet. It has also
been shown on a real TV. The screen follows the language of the device: Dutch or English.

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

### Player, updates and the rolling CD

The screen follows the player that is playing. You can pick a fixed player in the settings.

**Updating the plugin:** Music Assistant looks for updates once a day. Do you want a new version right
away? Open the menu of the **Marketplace** and choose **Check for changes**.

**After an update** of the plugin, an open screen loads the new version by itself (from version 0.1.3).

**The rolling CD:** once in a while the CD rolls over the cover (from version 0.1.3). Choose how often
in the settings of the plugin. With 0 it never rolls.

### Sing along

Choose **View**, then **Sing along** in the settings of the plugin (from version 0.1.7). You then see
four calm lines of lyrics instead of the cover, with the current line in colour. Before the singing
starts, three dots count down.

- This needs timed lyrics, see [Lyrics](#lyrics). A track without them shows the cover as usual.
- A whole line changes colour at once, not word by word.
- The choice applies to all your screens.

## Your own images and lyrics

You do not have to do anything: Music Assistant looks up missing images and lyrics online. Do you
have your own files next to your music? Then the screen shows those first.

```text
Music/
  Artist name/
    logo.png             artist logo, transparent
    fanart.jpg           large background photo
    fanart1.jpg          more background photos: fanart1, fanart2, fanart3 ...
    landscape.jpg        another background photo
    artist.jpg           small artist photo
    artist.nfo           story about the artist
    Album name/
      cover.jpg          album cover
      discart.png        the spinning CD, transparent
      01 Track.flac
      01 Track.lrc       lyrics with times, same name as the track
```

- **Use exactly these names, in lower case.** `Logo.png` does not work.
- `folder.jpg` also works for the cover and for the small artist photo.
- Images may be `jpg`, `jpeg`, `png` or `gif`. Use `png` for the logo and the CD, because those
  need transparent parts.
- The artist folder must have the name of the artist, with the albums inside it.

**Coming from Kodi?** Some names are different. Copy these files instead of renaming them, so Kodi
keeps working:

| Kodi | Music Assistant |
|---|---|
| `clearlogo.png` | `logo.png` |
| `cdart.png` | `discart.png` |

**Several background photos?** The screen shows up to 8 per artist, your own first, and changes
them every 20 seconds. You can change that time in the settings of the plugin. The numbered photos
(from version 0.1.1) are found by the plugin itself, in local folders and on a NAS, also when you
add them later.

**Added an image later?** Music Assistant does not notice other new images by itself. Open the menu of the artist
or album and choose **Update metadata**.

This works for music in your own folders or on a NAS. For streaming services, Music Assistant only
uses the images it finds online.

### Lyrics

The screen shows lyrics that follow the music. That only works with **timed** lyrics: text that
says when each line is sung. Text without times is not shown.

Lyrics come from one of these places:

1. **A `.lrc` file next to the track**, with exactly the same name: `01 Track.flac` and
   `01 Track.lrc`.
2. **Timed lyrics inside the music file** itself.
3. **Online**, through LRCLIB. Music Assistant does this by itself when it finds nothing in your
   own files.

A `.lrc` file is plain text, with the time in minutes and seconds in front of each line:

```text
[00:12.50]First line of the song
[00:16.00]Second line of the song
```

You do not have to type these yourself. The free program
[LRCGET](https://github.com/tranxuanthang/lrcget) looks up lyrics for a whole music folder and saves
them as `.lrc` files.

**Added a `.lrc` file later?** Music Assistant finds it the next time it syncs your music folder.

**No lyrics on the screen?** Check that **Show lyrics** is on in the settings of the plugin. If a
music file holds lyrics without times, Music Assistant uses those and does not look online. A
`.lrc` file next to the track solves that.

## Good to know

- Anyone on your home network can open the page and see what is playing. No login is needed.
- The page is read-only: nobody can control or change anything with it.
- Requests from outside your network are refused. Behind a reverse proxy this depends on your
  proxy, see below.
- Casting goes through DashCast, a public Cast app of a third party. It is told the local address of
  the page.

### Can Music Assistant be reached from the internet?

Then check your reverse proxy. The plugin only sees that a visitor comes from outside if the proxy
passes the visitor's address on in the `X-Forwarded-For` header. Plain nginx does not do that by
itself. **Without that header, everyone on the internet counts as being on your home network, and
`/screen` is open to them.** They can then see what is playing, but cannot control anything.

**Use a secret code** (from version 0.1.2). Turn on **Ask for a secret code** in the settings of the
plugin and save. The address then ends in a code, and without it nobody can open the page:

- Open the settings again to see the new address, and use that one in a browser.
- The Android app asks for the code once. It needs app version 0.1.2 or newer.
- A Cast TV you pick with the TV icon gets the code by itself. DashCast then sees it too.
- Did the code leak? Turn it off, save, and turn it on again for a new one.

You can also block the page in the proxy. It keeps working at home, on the local address.
For nginx, inside the `server` block:

```nginx
location /screen {
    return 403;
}
```

Or pass the visitor's address on, in the `location` block that forwards to Music Assistant:

```nginx
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
```

To check it, open `/screen` on your public address with your phone on mobile data. You should get an
error, not the page.

## Development

The page is built from two files in `bron`. Run `python scripts/bouw_pagina.py` after a change and
never edit `music_screen/pagina.html` by hand. Comments in the code are in Dutch.

Large parts of the code were written with the help of Claude, an AI model.

## Licence

See [LICENSE](LICENSE).
