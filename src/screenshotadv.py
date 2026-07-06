import os
import io
import re
import base64
from datetime import datetime

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.utilities.types import Image
import pyautogui
from openai import OpenAI
import apikeys

mcp = FastMCP("ScreenshotTool")

SCREENSHOT_DIR = r"D:\krishna-codejournal\kcj-mcp-starter\screenshots"

# Requires OPENAI_API_KEY set as an environment variable
client = OpenAI(api_key=apikeys.get_openai_key())


def sanitize_description(text: str) -> str:
    """Turn a short caption into a safe filename fragment."""
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "_", text)
    return text[:50] or "screenshot"


def describe_image(png_bytes: bytes) -> str:
    """Ask OpenAI for a brief (3-5 word) description of the screenshot."""
    try:
        b64_image = base64.b64encode(png_bytes).decode("utf-8")
        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=30,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Describe this screenshot in 2-3 words, "
                                "plain lowercase, no punctuation. "
                                "Example: 'vscode python code editor'"
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{b64_image}"
                            },
                        },
                    ],
                }
            ],
        )
        return response.choices[0].message.content
    except Exception:
        return "screenshot"


@mcp.tool()
def capture_screenshot(filename: str = "") -> Image:
    """Capture a screenshot of the entire screen, save a copy to disk with an
    auto-generated descriptive filename, and return it as an inline Image so
    it renders directly in chat.
    Args:
        filename : Optional custom name for the saved file (without extension).
                   If not given, a description + timestamp is generated automatically.
    """
    try:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)

        screenshot = pyautogui.screenshot()
        img_byte_arr = io.BytesIO()
        screenshot.save(img_byte_arr, format="PNG")
        png_bytes = img_byte_arr.getvalue()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if not filename:
            description = describe_image(png_bytes)
            filename = f"{sanitize_description(description)}_{timestamp}"
        if not filename.endswith(".png"):
            filename += ".png"

        filepath = os.path.join(SCREENSHOT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(png_bytes)

        return Image(data=png_bytes, format="png")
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