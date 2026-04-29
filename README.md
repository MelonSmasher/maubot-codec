# maubot-codec

A [Maubot](https://github.com/maubot/maubot) plugin with quick paste & decode
utilities for everyday debugging: base64, URL encoding, hashes, and JWT.
Pure stdlib.

## Commands

- `!b64 encode <text>` — base64 encode UTF-8 text.
- `!b64 decode <text>` — base64 decode (forgiving about missing `=` padding).
- `!url encode <text>` — percent-encode (RFC 3986).
- `!url decode <text>` — percent-decode.
- `!hash <algo> <text>` — hexdigest. `algo` can be any of Python's
  `hashlib.algorithms_available` (commonly `md5`, `sha1`, `sha256`,
  `sha512`, `sha3_256`).
- `!jwt <token>` — split a JWT, base64url-decode header + payload, and
  pretty-print as JSON. **Signature is not verified** — this is a
  decode-and-inspect tool, not a validator.

All output is wrapped in a code block so it's easy to copy out cleanly.

## Build

No external Python dependencies. Set up a venv with `mbc` and build:

```bash
python3 -m venv venv
source venv/bin/activate
pip install maubot
mbc build
```

Produces `com.melonsmasher.codec-v0.1.0.mbp` in the project root.

## Install

In the Maubot UI:

1. **Plugins** tab → upload the `.mbp`. `com.melonsmasher.codec` appears.
2. **Instances** tab → New →
   - **ID**: `codec`
   - **Type**: `com.melonsmasher.codec`
   - **Primary user**: your bot account
   - **Enabled**: yes

## Config

| Key             | Default | Description                                            |
| --------------- | ------- | ------------------------------------------------------ |
| `allowed_users` | `[]`    | Allowlist of Matrix user IDs; empty = unrestricted     |

## License

MIT — see [LICENSE](LICENSE).
