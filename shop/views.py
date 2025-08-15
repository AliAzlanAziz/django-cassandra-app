# shops/views.py
import json
import uuid
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
from django.utils.timezone import now
from shop.models import Shop


def _authed(request):
    user_id = request.session.get("user_id")
    return user_id if request.session.get("is_authenticated") and user_id else None


def _json_error(msg: str, status: int = 400):
    return JsonResponse({"ok": False, "error": msg}, status=status)


@csrf_exempt
def shop_create_read(request):
    """
    POST /shop/create     -> create a shop (owner = session user)
    GET  /shop/read     -> list shops owned by session user
    """
    owner_id = _authed(request)
    if not owner_id:
        return _json_error("Authentication required.", 401)

    if request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return _json_error("Invalid JSON payload.", 400)

        name = (payload.get("name") or "").strip()
        description = (payload.get("description") or "").strip() or None
        location = (payload.get("location") or "").strip() or None
        if not name:
            return _json_error("Field 'name' is required.", 400)

        shop = Shop.create(
            owner_id=owner_id,
            name=name,
            description=description,
            location=location,
            created_at=now(),
        )
        return JsonResponse(
            {
                "ok": True,
                "shop": {
                    "id": str(shop.id),
                    "name": shop.name,
                    "description": shop.description,
                    "location": shop.location,
                },
            },
            status=201,
        )

    if request.method == "GET":
        # Single-table model: owner_id is not the partition key -> allow_filtering()
        shops = (
            Shop.objects.filter()
            .allow_filtering()
            .all()
        )
        data = [
            {
                "id": str(s.id),
                "owner": s.owner_id,
                "name": s.name,
                "description": s.description,
                "location": s.location,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in shops
        ]
        return JsonResponse({"ok": True, "shops": data}, status=200)

    return HttpResponseNotAllowed(["POST", "GET"])


@csrf_exempt
def shop_update_delete(request, shop_id: str):
    """
    PUT    /shop/update/<uuid:shop_id>  -> update own shop
    DELETE /shop/delete/<uuid:shop_id>  -> delete own shop
    """
    owner_id = _authed(request)
    if not owner_id:
        return _json_error("Authentication required.", 401)

    # Fetch by primary key, then authorize by comparing owner_id
    shop = Shop.objects(id=shop_id).first()
    if not shop:
        return _json_error("Shop not found.", 404)
    if shop.owner_id != uuid.UUID(owner_id):
        return _json_error("Forbidden: not your shop.", 403)

    if request.method == "PUT":
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return _json_error("Invalid JSON payload.", 400)

        # Update allowed fields if provided
        if "name" in payload:
            name = (payload["name"] or "").strip()
            if not name:
                return _json_error("Field 'name' cannot be empty.", 400)
            shop.name = name
        if "description" in payload:
            desc = (payload["description"] or "").strip()
            shop.description = desc or None
        if "location" in payload:
            loc = (payload["location"] or "").strip()
            shop.location = loc or None

        shop.save()
        return JsonResponse(
            {
                "ok": True,
                "shop": {
                    "id": str(shop.id),
                    "name": shop.name,
                    "description": shop.description,
                    "location": shop.location,
                },
            },
            status=200,
        )

    if request.method == "DELETE":
        shop.delete()
        return JsonResponse({"ok": True}, status=200)

    return HttpResponseNotAllowed(["PUT", "DELETE"])
