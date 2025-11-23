# app/xai/routes.py
from flask import Blueprint, request, jsonify
from app.xai.shap_explainer import explain_shap
from app.xai.lime_explainer import explain_lime

xai_bp = Blueprint("xai", __name__, url_prefix="/api/xai")

@xai_bp.route("/explain", methods=["POST"])
def explain():
    """
    POST JSON: { "text": "...", "method": "shap"|"lime" }
    Response: JSON explanation
    """
    data = request.get_json(force=True)
    text = data.get("text", "")
    method = data.get("method", "shap")
    if not text:
        return jsonify({"error": "text field is required"}), 400
    try:
        if method == "lime":
            result = explain_lime(text)
        else:
            result = explain_shap(text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
