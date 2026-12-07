import os

import decky

import ssh_toggle


def settings_dir() -> str:
    return getattr(decky, "DECKY_PLUGIN_SETTINGS_DIR", None) or os.environ.get(
        "DECKY_PLUGIN_SETTINGS_DIR", os.path.dirname(os.path.abspath(__file__))
    )


class Plugin:
    service: str | None = None
    settings: ssh_toggle.Settings

    async def _service(self) -> str | None:
        if not self.service:
            self.service = await ssh_toggle.find_service()
        return self.service

    async def status(self) -> dict:
        server = await ssh_toggle.read_status(await self._service())
        return {**server.to_dict(), "end_sessions": self.settings.end_sessions, "error": None}

    async def set_ssh(self, on: bool) -> dict:
        service = await self._service()
        error = None
        if service:
            error = await ssh_toggle.set_running(service, on)
            if error:
                decky.logger.error(error)
            elif not on and self.settings.end_sessions:
                await ssh_toggle.end_sessions()
        server = await ssh_toggle.read_status(service)
        return {**server.to_dict(), "error": error}

    async def set_end_sessions(self, value: bool) -> bool:
        self.settings.end_sessions = bool(value)
        self.settings.save()
        return self.settings.end_sessions

    async def _main(self) -> None:
        self.settings = ssh_toggle.Settings(settings_dir())
        self.settings.load()
        decky.logger.info(f"SSH Toggle loaded, service: {await self._service() or 'none found'}")

    async def _unload(self) -> None:
        pass
