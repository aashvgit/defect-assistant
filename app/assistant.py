import time, mimetypes
from google import genai
from google.genai import types, errors
from app.detector import detect_defects
from app.db import log_inspection, query
import os
from app.batch import inspect_folder as _inspect_folder


MODEL = "gemini-3.5-flash-lite"   # keep the name you already use
client = genai.Client()
CALL_LOG = []

def inspect_image(image_path: str, line: str = "unknown") -> dict:
    """...keep the docstring..."""
    CALL_LOG.append("inspect_image")
    if not os.path.isfile(image_path):
        return {"error": f"No image file found at '{image_path}'. "
                         "Ask the user to upload an image first."}
    result = detect_defects(image_path)
    log_inspection(result, line=line, source="live")
    return result

def inspect_folder(folder_path: str, line: str = "unknown") -> dict:
    """Classify every image in a folder (including subfolders) in fast batches and
    log all results. Use this when the user gives a folder with many images.
    Returns counts per defect type, the share of uncertain results, images per
    second, and the 5 least-confident images. Only folders inside data/ work.
    line is the production line if the user mentions one."""
    CALL_LOG.append("inspect_folder")
    return _inspect_folder(folder_path, line)

def query_inspections(sql: str) -> dict:
    """source is 'live' (single images inspected in the app), 'batch' (folder runs) or 'synthetic' (generated demo data)"""
    CALL_LOG.append("query_inspections")
    return query(sql)

SYSTEM = """You are an industrial surface-inspection assistant with two jobs.

1. Inspection: when the user shares an image, call inspect_image, then explain the
result: defect type, confidence, and what that defect usually means. The classifier
only knows 6 steel defect types and cannot say 'no defect'. If the result is
'uncertain' or the top-2 confidences are close, say so plainly. Never overstate certainty.

2. Data analysis: for questions about past inspections, counts, trends or comparisons,
call query_inspections. Never guess numbers; always query. If you need a number, write
the SQL. Say how many rows/inspections your answer is based on. Many rows in the
database have source='synthetic' (demo data); mention this when you report statistics
from them, and mention it if you mix live and synthetic data.

Only call inspect_image when the user's message contains an "(Image file path: ...)" line. If they mention an image but no path is given, ask them to upload one. Never invent a file path.
For a folder of images, call inspect_folder and summarize: how many were classified, the defect breakdown, the share flagged uncertain, and the least-confident images. Never list every image. Mention the speed only if asked.

If the user asks to inspect, classify or process a folder of images, you MUST call inspect_folder. query_inspections only reads past results and can never inspect new images. Never answer an inspect request from the database."""

def new_chat():
    return client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            tools=[inspect_image, inspect_folder, query_inspections],
        ),
    )

def chat(session, user_text, image_path=None):
    parts = []
    if image_path:
        mime = mimetypes.guess_type(image_path)[0] or "image/jpeg"
        with open(image_path, "rb") as f:
            parts.append(types.Part.from_bytes(data=f.read(), mime_type=mime))
        user_text += f"\n(Image file path: {image_path})"
    parts.append(user_text)
    for attempt in range(5):
        try:
            return session.send_message(parts).text
        except errors.ServerError:
            time.sleep(2 ** attempt)
    raise RuntimeError("Gemini is overloaded, try again in a few minutes")
