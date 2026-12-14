"""Start file for bot hosts that run main.py (bot-hosting.net and similar). Starts the CMCPVP bot."""
import runpy
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here / "bot"), str(here)]
runpy.run_path(str(here / "bot" / "cmcpvp_bot.py"), run_name="__main__")
