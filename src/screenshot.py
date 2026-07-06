import os
import io
from datetime import datetime

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.utilities.types import Image
import pyautogui

mcp = FastMCP("ScreenshotTool")

SCREENSHOT_DIR = r"D:\krishna-codejournal\kcj-mcp-starter\screenshots"


@mcp.tool()
def capture_screenshot(filename: str = "") -> Image:
    """Capture a screenshot of the entire screen, save a copy to disk,
    and return it as an inline Image so it renders directly in chat.
    Args:
        filename : Optional name for the saved file (without extension).
                   If not given, a timestamp is used.
    """
    try:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)

        if not filename:
            filename = datetime.now().strftime("screenshot_%Y%m%d_%H%M%S")
        if not filename.endswith(".png"):
            filename += ".png"

        filepath = os.path.join(SCREENSHOT_DIR, filename)

        screenshot = pyautogui.screenshot()
        screenshot.save(filepath, format="PNG")

        img_byte_arr = io.BytesIO()
        screenshot.save(img_byte_arr, format="PNG")
        img_byte_arr.seek(0)

        return Image(data=img_byte_arr.read(), format="png")
    except Exception as e:
        return Image(data=str(e).encode(), format="png")


@mcp.tool()
def list_screenshots() -> str:
    """List all saved screenshot files."""
    try:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        files = [f for f in os.listdir(SCREENSHOT_DIR) if f.endswith(".png")]
        if not files:
            return "No screenshots found yet."
        return "Available screenshots:\n" + "\n".join(f"- {f}" for f in files)
    except Exception as e:
        return f"Failed to list screenshots: {e}"


if __name__ == "__main__":
    mcp.run()