from fastapi.responses import HTMLResponse
from fastapi import FastAPI
from fastapi import Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from database import get_connection
from fastapi import Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
templates = Jinja2Templates(directory="templates")


# 入力データの型（/add で受け取る形）
class Workout(BaseModel):
    date: str
    name: str
    weight: int
    reps: int


# ✅ DBにテーブルがなければ作る（超重要）
def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            name TEXT,
            weight INTEGER,
            reps INTEGER
        )
    """)
    conn.commit()
    conn.close()


# ✅ サーバー起動時に自動で init_db() を実行
@app.on_event("startup")
def on_startup():
    init_db()


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/list")
def list_workouts(request: Request):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workouts ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    return templates.TemplateResponse(
        "list.html",
        {"request": request, "workouts": rows}
    )

@app.get("/add")
def add_form(request: Request):
    return templates.TemplateResponse("add.html", {"request": request})

@app.post("/add")
def add_workout(
    request: Request,
    date: str = Form(...),
    name: str = Form(...),
    weight: int = Form(...),
    reps: int = Form(...)
):
    # -------------------------
    # ① エラー用辞書を作成
    # -------------------------
    errors = {}

    # name バリデーション
    if len(name.strip()) == 0 or len(name) > 50:
        errors["name_error"] = "Name must be 1–50 characters."

    # weight バリデーション
    if weight < 0:
        errors["weight_error"] = "Weight must be at least 0"

    # reps バリデーション
    if reps < 0:
        errors["reps_error"] = "Reps must be at least 0"

    # エラーがあればフォーム再表示（ここがたった1回）
    if errors:
        return templates.TemplateResponse(
            "add.html",
            {
                "request": request,
                **errors,  # ← name_error, weight_error, reps_error を展開
                "w": {
                    "date": date,
                    "name": name,
                    "weight": weight,
                    "reps": reps
                }
            }
        )

    # -------------------------
    # ② エラーなし → DB 保存
    # -------------------------
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO workouts (date, name, weight, reps) VALUES (?, ?, ?, ?)",
        (date, name, weight, reps)
    )
    conn.commit()
    conn.close()

    return RedirectResponse(url="/list", status_code=302)

@app.post("/delete/{id}")
def delete_workout(id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM workouts WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    # 削除したあと一覧へ戻る
    return RedirectResponse(url="/list", status_code=302)


@app.get("/edit/{id}")
def edit_form(request: Request, id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workouts WHERE id=?", (id,))
    row = cur.fetchone()
    conn.close()

    if row is None:
        return HTMLResponse("Record not found", status_code=404)

    return templates.TemplateResponse(
        "edit.html",
        {"request": request, "w": dict(row)}
    )


@app.post("/edit/{id}")
def update_workout(
    request: Request,
    id: int,
    date: str = Form(...),
    name: str = Form(...),
    weight: int = Form(...),
    reps: int = Form(...)
):
    # -------------------------
    # ① エラー用辞書を作成
    # -------------------------
    errors = {}

    # name
    if len(name.strip()) == 0 or len(name) > 50:
        errors["name_error"] = "Name must be 1–50 characters."

    # weight
    if weight < 0:
        errors["weight_error"] = "Weight must be at least 0"

    # reps
    if reps < 0:
        errors["reps_error"] = "Reps must be at least 0"

    # エラーがあればフォーム再表示
    if errors:
        return templates.TemplateResponse(
            "edit.html",
            {
                "request": request,
                **errors,
                "w": {
                    "id": id,
                    "date": date,
                    "name": name,
                    "weight": weight,
                    "reps": reps
                }
            }
        )

    # -------------------------
    # ② エラーなし → DB 更新
    # -------------------------
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE workouts SET date=?, name=?, weight=?, reps=? WHERE id=?",
        (date, name, weight, reps, id)
    )
    conn.commit()
    conn.close()

    return RedirectResponse(url="/list", status_code=302)


