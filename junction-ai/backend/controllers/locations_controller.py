"""Saved locations controller — protected (requires JWT)."""
from flask import g, request, jsonify
from models import saved_location_model as M
from middleware.validation import validate_saved_location, sanitize


def list_locations():
    return jsonify({"locations": M.list_for_user(g.user["id"])})


def add_location():
    data = request.get_json(silent=True) or {}
    ok, err = validate_saved_location(data)
    if not ok:
        return jsonify({"error": err}), 400
    lid = M.add(g.user["id"], sanitize(data["name"]),
                data["lat"], data["lon"], sanitize(data.get("city", "")))
    return jsonify({"ok": True, "id": lid}), 201


def delete_location(loc_id):
    deleted = M.remove(loc_id, g.user["id"])
    if not deleted:
        return jsonify({"error": "not found"}), 404
    return jsonify({"ok": True})
