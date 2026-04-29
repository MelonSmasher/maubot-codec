import base64
import hashlib
import json
import urllib.parse
from typing import Type

from mautrix.util.config import BaseProxyConfig, ConfigUpdateHelper
from maubot import Plugin, MessageEvent
from maubot.handlers import command


class Config(BaseProxyConfig):
    def do_update(self, helper: ConfigUpdateHelper) -> None:
        helper.copy("allowed_users")


class CodecPlugin(Plugin):
    async def start(self) -> None:
        await super().start()
        self.config.load_and_update()

    @classmethod
    def get_config_class(cls) -> Type[BaseProxyConfig]:
        return Config

    def _allowed(self, sender: str) -> bool:
        allowed = self.config["allowed_users"] or []
        return not allowed or sender in allowed

    # ----- !b64 -----

    @command.new("b64", help="Base64 encode/decode (e.g. !b64 encode hello)")
    async def b64(self, evt: MessageEvent) -> None:
        await evt.reply("Usage: `!b64 encode <text>` or `!b64 decode <text>`")

    @b64.subcommand("encode")
    @command.argument("text", required=True, pass_raw=True)
    async def b64_encode(self, evt: MessageEvent, text: str) -> None:
        if not self._allowed(evt.sender):
            return
        out = base64.b64encode(text.encode()).decode()
        await evt.reply(f"```\n{out}\n```")

    @b64.subcommand("decode")
    @command.argument("text", required=True, pass_raw=True)
    async def b64_decode(self, evt: MessageEvent, text: str) -> None:
        if not self._allowed(evt.sender):
            return
        # Forgiving padding: many tools omit the trailing '=' chars.
        padded = text + "=" * (-len(text) % 4)
        try:
            out = base64.b64decode(padded).decode("utf-8", errors="replace")
        except Exception as e:
            await evt.reply(f"Invalid base64: `{e}`")
            return
        await evt.reply(f"```\n{out}\n```")

    # ----- !url -----

    @command.new("url", help="URL encode/decode (e.g. !url encode 'a b')")
    async def url(self, evt: MessageEvent) -> None:
        await evt.reply("Usage: `!url encode <text>` or `!url decode <text>`")

    @url.subcommand("encode")
    @command.argument("text", required=True, pass_raw=True)
    async def url_encode(self, evt: MessageEvent, text: str) -> None:
        if not self._allowed(evt.sender):
            return
        await evt.reply(f"```\n{urllib.parse.quote(text, safe='')}\n```")

    @url.subcommand("decode")
    @command.argument("text", required=True, pass_raw=True)
    async def url_decode(self, evt: MessageEvent, text: str) -> None:
        if not self._allowed(evt.sender):
            return
        await evt.reply(f"```\n{urllib.parse.unquote(text)}\n```")

    # ----- !hash -----

    @command.new("hash", help="Hash text (e.g. !hash sha256 hello)")
    @command.argument("algo", required=True)
    @command.argument("text", required=True, pass_raw=True)
    async def hash_(self, evt: MessageEvent, algo: str, text: str) -> None:
        if not self._allowed(evt.sender):
            return
        algo = algo.lower()
        if algo not in hashlib.algorithms_available:
            await evt.reply(
                f"Unknown algorithm `{algo}`. Try sha256, sha1, md5, sha512, sha3_256."
            )
            return
        try:
            digest = hashlib.new(algo, text.encode()).hexdigest()
        except Exception as e:
            await evt.reply(f"Hash failed: `{e}`")
            return
        await evt.reply(f"```\n{digest}\n```")

    # ----- !jwt -----

    @command.new("jwt", help="Decode a JWT (signature NOT verified)")
    @command.argument("token", required=True)
    async def jwt_(self, evt: MessageEvent, token: str) -> None:
        if not self._allowed(evt.sender):
            return
        parts = token.split(".")
        if len(parts) < 2:
            await evt.reply("Invalid JWT (expected `header.payload[.signature]`).")
            return

        def b64url_decode(part: str) -> str:
            padded = part + "=" * (-len(part) % 4)
            return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")

        try:
            header = json.loads(b64url_decode(parts[0]))
            payload = json.loads(b64url_decode(parts[1]))
        except Exception as e:
            await evt.reply(f"Failed to decode JWT: `{e}`")
            return

        body = (
            f"header:\n{json.dumps(header, indent=2)}\n\n"
            f"payload:\n{json.dumps(payload, indent=2)}"
        )
        await evt.reply(
            f"**JWT** (signature **not** verified)\n```\n{body}\n```"
        )
