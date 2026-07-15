from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from database import conn, cursor

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key="jobhunt_secret_key"
)

templates = Jinja2Templates(
    directory="templates"
)

# =========================
# HOME
# =========================

@app.get("/")
def home(request: Request):

    user = request.session.get("user")

    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "user": user
        }
    )


# =========================
# LOGIN PAGE
# =========================

@app.get("/login")
def login(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# =========================
# LOGIN USER
# =========================

@app.post("/login")
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):

    cursor.execute(
        """
        SELECT * FROM users
        WHERE email = ?
        AND password = ?
        """,
        (email, password)
    )

    user = cursor.fetchone()

    if not user:

        return """
        <h2>Invalid Email Or Password</h2>
        <br>
        <a href='/login'>Try Again</a>
        """

    request.session["user"] = {
        "id": user[0],
        "name": user[1],
        "email": user[2]
    }

    return RedirectResponse(
        url="/jobs",
        status_code=303
    )
# =========================
# LOGOUT
# =========================

@app.get("/logout")
def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303
    )


# =========================
# REGISTER PAGE
# =========================

@app.get("/register")
def register(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )


# =========================
# REGISTER USER
# =========================

@app.post("/register")
def register_user(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE email = ?
        """,
        (email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:

        return """
        <h2>Email Already Registered</h2>
        <br>
        <a href='/register'>Go Back</a>
        """

    cursor.execute(
        """
        INSERT INTO users(
            name,
            email,
            password
        )
        VALUES (?, ?, ?)
        """,
        (
            name,
            email,
            password
        )
    )

    conn.commit()

    return RedirectResponse(
        url="/login",
        status_code=303
    )


# =========================
# USERS DASHBOARD
# =========================

@app.get("/users")
def users(request: Request):

    cursor.execute(
        """
        SELECT *
        FROM users
        ORDER BY id DESC
        """
    )

    data = cursor.fetchall()

    return templates.TemplateResponse(
        request=request,
        name="users.html",
        context={
            "users": data
        }
    )
# =========================
# EDIT USER PAGE
# =========================

@app.get("/edit/{user_id}")
def edit_user(
    user_id: int,
    request: Request
):

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE id = ?
        """,
        (user_id,)
    )

    user = cursor.fetchone()

    return templates.TemplateResponse(
        request=request,
        name="edit_user.html",
        context={
            "user": user
        }
    )


# =========================
# UPDATE USER
# =========================

@app.post("/edit/{user_id}")
def update_user(
    user_id: int,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...)
):

    cursor.execute(
        """
        UPDATE users
        SET
            name = ?,
            email = ?,
            password = ?
        WHERE id = ?
        """,
        (
            name,
            email,
            password,
            user_id
        )
    )

    conn.commit()

    return RedirectResponse(
        url="/users",
        status_code=303
    )


# =========================
# DELETE USER
# =========================

@app.get("/delete/{user_id}")
def delete_user(user_id: int):

    cursor.execute(
        """
        DELETE FROM users
        WHERE id = ?
        """,
        (user_id,)
    )

    conn.commit()

    return RedirectResponse(
        url="/users",
        status_code=303
    )
# =========================
# POST JOB PAGE
# =========================

@app.get("/post-job")
def post_job(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="post_job.html"
    )


# =========================
# SAVE JOB
# =========================

@app.post("/post-job")
def save_job(
    request: Request,
    title: str = Form(...),
    company: str = Form(...),
    location: str = Form(...),
    salary: str = Form(...),
    description: str = Form(...)
):

    user = request.session.get("user")

    if not user:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    cursor.execute(
        """
        INSERT INTO jobs(
            title,
            company,
            location,
            salary,
            description
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            title,
            company,
            location,
            salary,
            description
        )
    )

    conn.commit()

    return RedirectResponse(
        url="/jobs",
        status_code=303
    )


# =========================
# JOBS PAGE
# =========================

@app.get("/jobs")
def jobs(request: Request):

    cursor.execute(
        """
        SELECT *
        FROM jobs
        ORDER BY id DESC
        """
    )

    jobs_data = cursor.fetchall()

    user = request.session.get("user")

    return templates.TemplateResponse(
        request=request,
        name="jobs.html",
        context={
            "jobs": jobs_data,
            "user": user
        }
    )

# =========================
# EDIT JOB PAGE
# =========================

@app.get("/edit-job/{job_id}")
def edit_job(
    job_id: int,
    request: Request
):

    cursor.execute(
        """
        SELECT *
        FROM jobs
        WHERE id = ?
        """,
        (job_id,)
    )

    job = cursor.fetchone()

    return templates.TemplateResponse(
        request=request,
        name="edit_job.html",
        context={
            "job": job
        }
    )


# =========================
# UPDATE JOB
# =========================

@app.post("/edit-job/{job_id}")
def update_job(
    job_id: int,
    title: str = Form(...),
    company: str = Form(...),
    location: str = Form(...),
    salary: str = Form(...),
    description: str = Form(...)
):

    cursor.execute(
        """
        UPDATE jobs
        SET
            title = ?,
            company = ?,
            location = ?,
            salary = ?,
            description = ?
        WHERE id = ?
        """,
        (
            title,
            company,
            location,
            salary,
            description,
            job_id
        )
    )

    conn.commit()

    return RedirectResponse(
        url="/jobs",
        status_code=303
    )


# =========================
# DELETE JOB
# =========================

@app.get("/delete-job/{job_id}")
def delete_job(job_id: int):

    cursor.execute(
        """
        DELETE FROM jobs
        WHERE id = ?
        """,
        (job_id,)
    )

    conn.commit()

    return RedirectResponse(
        url="/jobs",
        status_code=303
    )

# =========================
# APPLY JOB PAGE
# =========================

@app.get("/apply-job/{job_id}")
def apply_job(
    job_id: int,
    request: Request
):

    user = request.session.get("user")

    if not user:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    cursor.execute(
        """
        SELECT *
        FROM jobs
        WHERE id = ?
        """,
        (job_id,)
    )

    job = cursor.fetchone()

    return templates.TemplateResponse(
        request=request,
        name="apply_job.html",
        context={
            "job": job,
            "user": user
        }
    )


# =========================
# SAVE APPLICATION
# =========================

@app.post("/apply-job/{job_id}")
def save_application(
    request: Request,
    job_id: int,
    applicant_name: str = Form(...),
    applicant_email: str = Form(...)
):

    cursor.execute(
        """
        SELECT title
        FROM jobs
        WHERE id = ?
        """,
        (job_id,)
    )

    job = cursor.fetchone()

    cursor.execute(
        """
        INSERT INTO applications(
            applicant_name,
            applicant_email,
            job_id,
            job_title
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            applicant_name,
            applicant_email,
            job_id,
            job[0]
        )
    )

    conn.commit()

    return RedirectResponse(
        url="/my-applications",
        status_code=303
    )

# =========================
# MY APPLICATIONS
# =========================

@app.get("/my-applications")
def my_applications(request: Request):

    user = request.session.get("user")

    if not user:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    cursor.execute(
        """
        SELECT *
        FROM applications
        WHERE applicant_email = ?
        ORDER BY id DESC
        """,
        (user["email"],)
    )

    data = cursor.fetchall()

    return templates.TemplateResponse(
        request=request,
        name="applications.html",
        context={
            "applications": data
        }
    )


# =========================
# ALL APPLICATIONS
# =========================

@app.get("/applications")
def applications(request: Request):

    cursor.execute(
        """
        SELECT *
        FROM applications
        ORDER BY id DESC
        """
    )

    data = cursor.fetchall()

    return templates.TemplateResponse(
        request=request,
        name="applications.html",
        context={
            "applications": data
        }
    )
