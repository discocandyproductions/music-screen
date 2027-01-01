# Your own images and lyrics

[Back to the README](../README.md) · [Nederlands](images-and-lyrics.nl.md)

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
them every 20 seconds. You can change that time in the settings of the plugin. The numbered photos are found by the plugin itself, in local folders and on a NAS, also when you
add them later.

**Added an image later?** Music Assistant does not notice other new images by itself. Open the menu of the artist
or album and choose **Update metadata**.

This works for music in your own folders or on a NAS. For streaming services, Music Assistant only
uses the images it finds online.

## Lyrics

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

**No lyrics on the screen?** Check that **View** is not set to **Without lyrics** in the settings of
the plugin. If a music file holds lyrics without times, Music Assistant uses those and does not look online. A
`.lrc` file next to the track solves that.
