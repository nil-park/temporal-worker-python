import asyncio
import signal
from logging import Logger

_shutdown_event: asyncio.Event | None = None
_handlers_installed: bool = False


def get_shutdown_event() -> asyncio.Event:
    """Return a singleton asyncio.Event set when shutdown is requested."""
    global _shutdown_event
    if _shutdown_event is None:
        _shutdown_event = asyncio.Event()
    return _shutdown_event


def ensure_signal_handlers(logger: Logger) -> None:
    """Install SIGINT/SIGTERM handlers once that set the shutdown event.

    Safe to call multiple times.
    """
    global _handlers_installed
    if _handlers_installed:
        return
    try:
        loop = asyncio.get_running_loop()

        def _make_handler(sig_label: str):
            def _handler() -> None:
                logger.info(f"Shutdown signal ({sig_label}) received. Preparing to exit gracefully...")
                get_shutdown_event().set()

            return _handler

        loop.add_signal_handler(signal.SIGINT, _make_handler("SIGINT"))
        loop.add_signal_handler(signal.SIGTERM, _make_handler("SIGTERM"))
        _handlers_installed = True
    except (RuntimeError, NotImplementedError):
        # No running loop or signals unsupported (e.g., Windows). We'll fall back to polling in waiters.
        _handlers_installed = False


async def wait_for_shutdown(logger: Logger) -> None:
    """Wait until the global shutdown event is set, installing handlers if possible."""
    ensure_signal_handlers(logger)
    event = get_shutdown_event()
    if _handlers_installed:
        await event.wait()
        logger.info("Shutdown complete. Exiting now.")
    else:
        # Fall back to sleep-poll if signals are unsupported
        while not event.is_set():
            await asyncio.sleep(0.5)
        logger.info("Shutdown requested. Exiting.")
