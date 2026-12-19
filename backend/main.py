import json
import os
import secrets
import sqlite3
from contextlib import closing
from threading import Lock

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from markdown_it import MarkdownIt
from pydantic import BaseModel, Field

from chatbot import ROOT, answer

app = FastAPI()
public = ROOT / "public"
runtime = ROOT / "runtime"
runtime.mkdir(exist_ok=True)
db = runtime / "egat-archive.sqlite3"
markdown = MarkdownIt("commonmark", {"html": False}).disable(["image","link","autolink"])
locks = [Lock() for _ in range(64)]
with closing(sqlite3.connect(db)) as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY)")
    conn.execute("""CREATE TABLE IF NOT EXISTS turns(id INTEGER PRIMARY KEY, session TEXT,
                 question TEXT, answer TEXT, sources TEXT)""")


def session(request, response):
    token = request.cookies.get("egat_chat", "")
    with closing(sqlite3.connect(db)) as conn, conn:
        if not conn.execute("SELECT 1 FROM sessions WHERE id=?", (token,)).fetchone():
            token = secrets.token_urlsafe(32)
            conn.execute("INSERT INTO sessions VALUES (?)", (token,))
            response.set_cookie("egat_chat", token, httponly=True, samesite="strict",
                                secure=os.getenv("COOKIE_SECURE") == "1", max_age=2592000)
    return token


def format_turn(q, a, refs):
    return {"question": q, "html": markdown.render(a), "sources": json.loads(refs)}


@app.get("/api/chat")
def history(request: Request, response: Response):
    sid = session(request, response)
    response.headers["Cache-Control"] = "no-store"
    with closing(sqlite3.connect(db)) as conn:
        return [format_turn(*row) for row in conn.execute(
            "SELECT question,answer,sources FROM turns WHERE session=? ORDER BY id", (sid,))]


class Message(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


@app.post("/api/chat")
def chat(message: Message, request: Request, response: Response):
    sid = session(request, response)
    question = message.question.strip()
    if not question:
        raise HTTPException(422, "กรุณาพิมพ์คำถาม")
    with locks[hash(sid) % len(locks)], closing(sqlite3.connect(db)) as conn, conn:
        rows = conn.execute("SELECT question,answer FROM turns WHERE session=? ORDER BY id DESC LIMIT 8",
                            (sid,)).fetchall()
        memory = [item for q,a in reversed(rows) for item in (("user",q),("model",a))]
        try:
            reply, sources = answer(question, memory)
        except Exception:
            raise HTTPException(503, "ติดต่อ Gemini หรืออ่านฐานความรู้ไม่ได้ กรุณาลองอีกครั้ง") from None
        refs = json.dumps(sources, ensure_ascii=False)
        conn.execute("INSERT INTO turns(session, question, answer, sources) VALUES (?,?,?,?)",
                     (sid, question, reply, refs))
        return format_turn(question, reply, refs)


@app.delete("/api/chat")
def reset(request: Request, response: Response):
    sid = session(request, response)
    with locks[hash(sid) % len(locks)], closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("DELETE FROM turns WHERE session=?", (sid,))
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
@app.get("/about.html", response_class=HTMLResponse)
def page(request: Request):
    return (public / "index.html").read_text(encoding="utf-8-sig")


app.mount("/assets", StaticFiles(directory=public / "assets"), name="assets")
