# users/views.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.timezone import now
from django.contrib.auth.hashers import make_password, check_password
from django.views.decorators.http import require_GET

from user.models import User


def _json_error(message: str, status: int = 400):
    return JsonResponse({"ok": False, "error": message}, status=status)


@csrf_exempt
def signup(request):
    if request.method != "POST":
        return _json_error("Only POST is allowed.", 405)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return _json_error("Invalid JSON payload.", 400)

    username = (payload.get("username") or "").strip()
    email = (payload.get("email") or "").strip()
    password = payload.get("password")
    if not username or not email or not password:
        return _json_error("username, email, and password are required.", 400)

    # Simple uniqueness check (single-table; uses allow_filtering)
    existing = User.objects.filter(username=username).allow_filtering().first()
    if existing:
        return _json_error("Username already taken.", 409)

    user = User.create(
        username=username,
        email=email,
        password_hash=make_password(password),
        is_active=True,
        created_at=now(),
    )

    # (optional but handy) auto-login after signup
    request.session["user_id"] = str(user.id)
    request.session["username"] = user.username
    request.session["is_authenticated"] = True

    return JsonResponse(
        {"ok": True, "user": {"id": str(user.id), "username": user.username, "email": user.email}},
        status=201,
    )


@csrf_exempt
def signin(request):
    if request.method != "POST":
        return _json_error("Only POST is allowed.", 405)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return _json_error("Invalid JSON payload.", 400)

    username = (payload.get("username") or "").strip()
    password = payload.get("password")
    if not username or not password:
        return _json_error("username and password are required.", 400)

    # Single-table lookup (production: prefer an indexed/lookup table)
    user = User.objects.filter(username=username).allow_filtering().first()
    if not user or not user.is_active:
        return _json_error("Invalid credentials.", 401)
    if not check_password(password, user.password_hash):
        return _json_error("Invalid credentials.", 401)

    # establish the session
    request.session["user_id"] = str(user.id)
    request.session["username"] = user.username
    request.session["is_authenticated"] = True

    return JsonResponse(
        {"ok": True, "user": {"id": str(user.id), "username": user.username, "email": user.email}},
        status=200,
    )

@require_GET
def is_signed_in(request):
    """
    Return the current user's session info, or 401 if not logged in.
    """
    if not request.session.get("is_authenticated"):
        return _json_error("Authentication required.", 401)

    return JsonResponse(
        {
            "ok": True,
            "user": {
                "id": request.session.get("user_id"),
                "username": request.session.get("username"),
            },
        },
        status=200,
    )