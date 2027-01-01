# Can Music Assistant be reached from the internet?

[Back to the README](../README.md) · [Nederlands](internet.nl.md)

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
