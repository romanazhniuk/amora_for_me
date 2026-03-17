from __future__ import annotations

import html

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from api.models import SurveyResult
from api.survey_catalog import get_questions
from api.survey_scoring import advice_to_json, derive_state_and_advice


User = get_user_model()


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def health(_request):
    return Response({"ok": True})


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register(request):
    payload = request.data or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    full_name = (payload.get("full_name") or "").strip()

    if not email or not password:
        return Response({"detail": "email and password are required"}, status=400)
    if len(password) < 8:
        return Response({"detail": "password must be at least 8 characters"}, status=400)

    # lightweight validation (no DNS checks)
    if "@" not in email or "." not in email.split("@")[-1]:
        return Response({"detail": "invalid email"}, status=400)

    try:
        validate_password(password)
    except ValidationError:
        # keep response simple for the UI
        return Response({"detail": "password does not meet requirements"}, status=400)

    username = email
    if User.objects.filter(username=username).exists():
        return Response({"detail": "Email already registered"}, status=400)

    user = User.objects.create_user(username=username, email=email, password=password)
    if full_name:
        user.first_name = full_name
        user.save(update_fields=["first_name"])

    return Response({"id": user.id, "email": user.email, "full_name": user.first_name or None}, status=201)


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login(request):
    payload = request.data or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    if not email or not password:
        return Response({"detail": "email and password are required"}, status=400)

    user = authenticate(request, username=email, password=password)
    if not user:
        return Response({"detail": "Incorrect email or password"}, status=400)

    refresh = RefreshToken.for_user(user)
    return Response({"access_token": str(refresh.access_token), "token_type": "bearer"})


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    user = request.user
    return Response({"id": user.id, "email": user.email, "full_name": user.first_name or None})


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def survey_questions(request):
    group = (request.query_params.get("group") or "").strip()
    try:
        qs = get_questions(group)
    except ValueError:
        return Response({"detail": "Unknown group"}, status=400)

    return Response(
        {
            "group": group,
            "questions": [
                {
                    "id": q.id,
                    "text": q.text,
                    "options": [{"id": o.id, "label": o.label, "score": o.score} for o in q.options],
                }
                for q in qs
            ],
        }
    )


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def survey_submit(request):
    payload = request.data or {}
    group = payload.get("group")
    answers = payload.get("answers") or {}
    if group not in ("teen", "adult"):
        return Response({"detail": "Unknown group"}, status=400)
    if not isinstance(answers, dict):
        return Response({"detail": "answers must be an object"}, status=400)

    qs = get_questions(group)
    score_by_qid = {q.id: {o.id: o.score for o in q.options} for q in qs}

    total = 0
    for q in qs:
        if q.id not in answers:
            return Response({"detail": f"Missing answer for '{q.id}'"}, status=400)
        opt_id = answers[q.id]
        try:
            total += score_by_qid[q.id][opt_id]
        except KeyError:
            return Response({"detail": f"Invalid option '{opt_id}' for '{q.id}'"}, status=400)

    state, advice = derive_state_and_advice(total_score=total, group=group)
    SurveyResult.objects.create(
        user=request.user,
        group=group,
        total_score=total,
        state=state,
        advice_json=advice_to_json(advice),
    )

    return Response({"group": group, "total_score": total, "state": state, "advice": advice})


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def debug_survey(request):
    base = request.build_absolute_uri("/").rstrip("/")
    body = f"""
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Amora debug survey</title>
    <style>
      body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 24px; max-width: 760px; }}
      .row {{ margin-bottom: 12px; }}
      label {{ display:block; font-weight: 600; margin-bottom: 6px; }}
      select, input {{ width: 100%; padding: 10px; }}
      button {{ padding: 10px 14px; }}
      pre {{ background: #f6f8fa; padding: 12px; overflow:auto; }}
      .hint {{ color: #555; font-size: 14px; }}
    </style>
  </head>
  <body>
    <h2>Debug: Entry survey</h2>
    <p class="hint">This page helps test the backend without the frontend. It uses <code>{html.escape(base)}</code>.</p>

    <div class="row">
      <label>1) Register (email/password)</label>
      <input id="email" placeholder="email" value="test@example.com" />
      <input id="password" placeholder="password (min 8)" value="password123" type="password" />
      <button id="registerBtn">Register</button>
    </div>

    <div class="row">
      <label>2) Login (get token)</label>
      <button id="loginBtn">Login</button>
    </div>

    <div class="row">
      <label>3) Choose group</label>
      <select id="group">
        <option value="teen">Школяр (13–17)</option>
        <option value="adult">Дорослий (18+)</option>
      </select>
      <button id="loadBtn">Load questions</button>
    </div>

    <div id="questions"></div>

    <div class="row">
      <button id="submitBtn">Submit survey</button>
    </div>

    <h3>Output</h3>
    <pre id="out"></pre>

    <script>
      const base = {html.escape(repr(base))};
      let token = null;
      let currentQuestions = [];

      function out(obj) {{
        document.getElementById("out").textContent = typeof obj === "string" ? obj : JSON.stringify(obj, null, 2);
      }}

      async function register() {{
        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;
        const res = await fetch(base + "/auth/register", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ email, password }})
        }});
        const data = await res.json();
        out({{ status: res.status, data }});
      }}

      async function login() {{
        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;
        const res = await fetch(base + "/auth/login", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ email, password }})
        }});
        const data = await res.json();
        token = data.access_token;
        out({{ status: res.status, token, data }});
      }}

      function renderQuestions(qs) {{
        const root = document.getElementById("questions");
        root.innerHTML = "";
        for (const q of qs) {{
          const wrap = document.createElement("div");
          wrap.className = "row";
          const label = document.createElement("label");
          label.textContent = q.text + " (" + q.id + ")";
          const sel = document.createElement("select");
          sel.id = "q_" + q.id;
          for (const o of q.options) {{
            const opt = document.createElement("option");
            opt.value = o.id;
            opt.textContent = o.label;
            sel.appendChild(opt);
          }}
          wrap.appendChild(label);
          wrap.appendChild(sel);
          root.appendChild(wrap);
        }}
      }}

      async function loadQuestions() {{
        const group = document.getElementById("group").value;
        const res = await fetch(base + "/survey/questions?group=" + encodeURIComponent(group));
        const data = await res.json();
        currentQuestions = data.questions || [];
        renderQuestions(currentQuestions);
        out({{ status: res.status, data }});
      }}

      async function submitSurvey() {{
        if (!token) {{
          out("Login first to get a token.");
          return;
        }}
        const group = document.getElementById("group").value;
        const answers = {{}};
        for (const q of currentQuestions) {{
          const sel = document.getElementById("q_" + q.id);
          answers[q.id] = sel.value;
        }}
        const res = await fetch(base + "/survey/submit", {{
          method: "POST",
          headers: {{
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
          }},
          body: JSON.stringify({{ group, answers }})
        }});
        const data = await res.json();
        out({{ status: res.status, data }});
      }}

      document.getElementById("registerBtn").addEventListener("click", register);
      document.getElementById("loginBtn").addEventListener("click", login);
      document.getElementById("loadBtn").addEventListener("click", loadQuestions);
      document.getElementById("submitBtn").addEventListener("click", submitSurvey);
    </script>
  </body>
</html>
"""
    return HttpResponse(body, content_type="text/html; charset=utf-8")

