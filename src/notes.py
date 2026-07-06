import os
import re
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("LocalNotesTool")

NOTES_DIR = r"D:\krishna-codejournal\kcj-mcp-starter\notes"


def sanitize_filename(name: str) -> str:
    """Convert a chat subject into a safe filename."""
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9\s-]", "", name)
    name = re.sub(r"\s+", "_", name)
    return name or "untitled"


@mcp.tool()
def add_content_to_file(subject: str, content: str) -> str:
    """Create a new markdown file named after the chat subject and save content to it.
    Args:
        subject : Short title/subject used as the filename (e.g. "MCP debugging session")
        content : The text content to save
    """
    try:
        os.makedirs(NOTES_DIR, exist_ok=True)
        filename = sanitize_filename(subject) + ".md"
        filepath = os.path.join(NOTES_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# {subject}\n\n{content}\n")
        return f"Content saved to {filepath}."
    except Exception as e:
        return f"Failed to add content: {e}"


@mcp.tool()
def list_notes() -> str:
    """List all saved note files in the notes folder."""
    try:
        os.makedirs(NOTES_DIR, exist_ok=True)
        files = [f for f in os.listdir(NOTES_DIR) if f.endswith(".md")]
        if not files:
            return "No notes found yet."
        return "Available notes:\n" + "\n".join(f"- {f}" for f in files)
    except Exception as e:
        return f"Failed to list notes: {e}"


@mcp.tool()
def read_content(filename: str = "") -> str:
    """Read the content of a note file. If no filename is given, lists all
    available files so the user can choose one first.
    Args:
        filename : Name of the .md file to read (optional, leave blank to see the list first)
    """
    try:
        os.makedirs(NOTES_DIR, exist_ok=True)
        files = [f for f in os.listdir(NOTES_DIR) if f.endswith(".md")]
        if not files:
            return "No notes found yet."

        if not filename:
            return "Which file would you like to read?\n" + "\n".join(f"- {f}" for f in files)

        if not filename.endswith(".md"):
            filename += ".md"

        if filename not in files:
            return f"'{filename}' not found. Available files:\n" + "\n".join(f"- {f}" for f in files)

        filepath = os.path.join(NOTES_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return content if content else "File is empty."
    except Exception as e:
        return f"Failed to read content: {e}"