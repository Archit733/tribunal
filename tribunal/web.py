"""The web pages. They show what the service and the database hold, and decide nothing themselves.

Rulings and arguments are left out of a page until the visitor's own verdict is saved (SPEC.md section 3.5).
"""

import re
import secrets
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Annotated, Any

from fastapi import Cookie, FastAPI, Form, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from markupsafe import Markup, escape

from tribunal.outputs import VERDICTS
from tribunal.roles import ADVOCATES, JUDGES, official_sheet
from tribunal.service import Refused, Tribunal
from tribunal.settings import VERSIONS
from tribunal.store import INTERRUPTED, RUNNING, Reading, StoredRun
from tribunal.workflow import FAILED, INCOMPLETE

HERE = Path(__file__).parent
MAX_BODY_BYTES = 200_000  # a sheet of 12,000 characters fits even when every one takes 12 bytes
MAX_REASON = 300
LOCAL = ("127.0.0.1", "localhost")
YEAR = 365 * 24 * 3600
HEADERS = {
    "Content-Security-Policy": (
        "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; connect-src 'self'; "
        "form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
    ),
    "Referrer-Policy": "no-referrer",  # A run's address is its only lock, so it must not travel to other sites.
    "X-Content-Type-Options": "nosniff",
    "X-Robots-Tag": "noindex",
    "Cache-Control": "no-store",
}

Text = Annotated[str, Form()]


def create_app(tribunal: Tribunal) -> FastAPI:
    app = FastAPI(title="The Tribunal", docs_url=None, redoc_url=None, openapi_url=None)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
    pages = Jinja2Templates(directory=HERE / "templates")
    pages.env.filters["sheet"] = sheet_as_html
    pages.env.globals.update(
        versions=VERSIONS, advocates=ADVOCATES, judges=JUDGES, verdicts=VERDICTS, max_reason=MAX_REASON)

    @app.middleware("http")
    async def guard(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        length = request.headers.get("content-length", "")
        if request.method == "POST" and not (length.isdecimal() and int(length) <= MAX_BODY_BYTES):
            response: Response = message(request, "That request is too large.", 413)
        else:
            response = await call_next(request)
        response.headers.update(HEADERS)
        return response

    def message(request: Request, text: str, status: int) -> Response:
        return pages.TemplateResponse(request, "message.html", {"text": text}, status)

    @app.exception_handler(404)
    async def not_found(request: Request, _: Exception) -> Response:
        return message(request, "There is no such page or run.", 404)

    def find(run_id: str) -> StoredRun:
        # Postgres cannot even look for a text that holds a zero byte.
        run = None if "\0" in run_id else tribunal.store.run(run_id)
        if run is None:
            raise HTTPException(404)
        return run

    def show_run(
        request: Request, run: StoredRun, reader: str, error: str = "", reason: str = "", status: int = 200
    ) -> Response:
        reading = tribunal.store.reading(run.id, reader) if reader else None
        # While one judge is asked again, the finished rulings stay open.
        open_now = reading is not None and (run.status != RUNNING or run.retrying is not None)
        return pages.TemplateResponse(request, "run.html", {
            "run": run, "states": role_states(run), "reading": reading, "error": error, "reason": reason,
            "problem": problem(run),
            # The one gate between the agents' words and the browser.
            "outcomes": run.outcomes if open_now else None,
        }, status)

    @app.get("/")
    def home(request: Request) -> Response:
        return pages.TemplateResponse(request, "home.html", {"examples": tribunal.store.examples()})

    def form(request: Request, sheet: str, error: str = "", status: int = 200, chosen: str = "") -> Response:
        return pages.TemplateResponse(request, "new.html", {
            "sheet": sheet, "error": error, "limit": tribunal.settings.max_sheet_characters, "chosen": chosen,
        }, status)

    @app.get("/new")
    def new(request: Request) -> Response:
        return form(request, official_sheet())

    @app.post("/runs")
    def start(request: Request, code: Text = "", sheet: Text = "", version: Text = "") -> Response:
        try:
            run_id = tribunal.start(code, sheet, version)
        except Refused as error:
            return form(request, sheet, str(error), error.status, version)
        return RedirectResponse(f"/runs/{run_id}", 303)

    @app.get("/runs/{run_id}")
    def read(request: Request, run_id: str, reader: Annotated[str, Cookie()] = "") -> Response:
        return show_run(request, find(run_id), reader)

    @app.get("/runs/{run_id}/progress")
    def progress(run_id: str) -> dict[str, Any]:
        run = find(run_id)
        return {"running": run.status == RUNNING, "roles": role_states(run)}

    @app.get("/runs/{run_id}/cost")
    def cost(request: Request, run_id: str) -> Response:
        run, calls = find(run_id), tribunal.store.calls(run_id)
        names = {role.id: role.name for role in ADVOCATES + JUDGES}
        return pages.TemplateResponse(request, "cost.html", {
            "run": run, "calls": calls, "names": names, "total": sum(call.cost for call in calls),
        })

    @app.post("/runs/{run_id}/verdict")
    def decide(
        request: Request, run_id: str, verdict: Text = "", reason: Text = "",
        reader: Annotated[str, Cookie()] = "",
    ) -> Response:
        run = find(run_id)
        reason = " ".join(reason.split())
        if verdict not in VERDICTS or not reason or len(reason) > MAX_REASON or "\0" in reason:
            error = f"Choose a verdict and give a reason of up to {MAX_REASON} characters."
            return show_run(request, run, reader, error, reason, 400)
        reader = reader or secrets.token_urlsafe(16)
        tribunal.store.save_reading(run_id, reader, Reading(verdict, reason))
        response = RedirectResponse(f"/runs/{run_id}", 303)
        response.set_cookie(
            "reader", reader, max_age=YEAR, httponly=True, samesite="lax",
            secure=request.url.hostname not in LOCAL)  # A public host serves HTTPS; this computer does not.
        return response

    @app.post("/runs/{run_id}/judges/{role_id}/retry")
    def retry(
        request: Request, run_id: str, role_id: str, code: Text = "", reader: Annotated[str, Cookie()] = ""
    ) -> Response:
        run = find(run_id)
        try:
            tribunal.retry(code, run_id, role_id)
        except Refused as error:
            return show_run(request, run, reader, str(error), status=error.status)
        return RedirectResponse(f"/runs/{run_id}", 303)

    return app


def role_states(run: StoredRun) -> dict[str, str]:
    """Each role as waiting, working, done, failed or not called. No output and no verdict."""
    argued = all(role.id in run.outcomes and not run.outcomes[role.id].failed for role in ADVOCATES)
    states = {}
    for role in ADVOCATES + JUDGES:
        outcome = run.outcomes.get(role.id)
        if run.retrying == role.id:
            states[role.id] = "working"
        elif outcome is not None:
            states[role.id] = "failed" if outcome.failed else "done"
        elif run.status != RUNNING:
            states[role.id] = "not finished" if run.status == INTERRUPTED else "not called"
        else:
            states[role.id] = "working" if role in ADVOCATES or argued else "waiting"
    return states


def problem(run: StoredRun) -> str:
    """What went wrong with the run as a whole, if anything did."""
    return {
        FAILED: "Failed. An advocate gave no usable argument. No judge was called, so there are no verdicts.",
        INCOMPLETE: "Incomplete. At least one judge gave no ruling.",
        INTERRUPTED: "Interrupted. The server or its database stopped during this run, so it was never finished.",
    }.get(run.status, "")


def sheet_as_html(text: str) -> Markup:
    """Show a charge sheet's headings, lists and bold words. Everything is escaped first, so nothing else gets in."""
    html: list[str] = []
    in_list = False
    for line in text.splitlines():
        safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", str(escape(line.strip())))
        item = safe.startswith("- ")
        if item != in_list:
            html.append("<ul>" if item else "</ul>")
            in_list = item
        if item:
            html.append(f"<li>{safe[2:]}</li>")
        elif safe.startswith("#"):
            html.append(f"<h3>{safe.lstrip('#').strip()}</h3>")
        elif safe:
            html.append(f"<p>{safe}</p>")
    if in_list:
        html.append("</ul>")
    return Markup("\n".join(html))  # noqa: S704 - every line was escaped above
