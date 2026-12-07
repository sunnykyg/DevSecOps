import os
import json
import boto3
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_app_secret():
    secret_name = os.environ.get("SECRET_NAME")
    region = os.environ.get("AWS_REGION", "us-east-1")
    if not secret_name:
        raise RuntimeError("Variable de entorno SECRET_NAME no configurada")
    client = boto3.client("secretsmanager", region_name=region)
    resp = client.get_secret_value(SecretId=secret_name)
    return json.loads(resp["SecretString"])

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "LogixPay-API"}), 200

@app.route("/api/v1/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    secret = get_app_secret()
    if data.get("username") == secret.get("username") and data.get("password") == secret.get("password"):
        return jsonify({"token": secret.get("password"), "message": "Autenticación exitosa"}), 200
    return jsonify({"error": "Credenciales inválidas"}), 401

@app.route("/api/v1/liquidaciones", methods=["GET"])
def liquidaciones():
    auth_header = request.headers.get("Authorization", "")
    secret = get_app_secret()
    expected = f"Bearer {secret.get('password')}"
    if auth_header != expected:
        return jsonify({"error": "No autorizado"}), 401

    datos = [
        {"id": "LIQ-1001", "guia": "GD-88412", "ruta": "Temuco - Concepción", "monto_clp": 485000, "estado": "Autorizada"},
        {"id": "LIQ-1002", "guia": "GD-88419", "ruta": "Los Ángeles - Valdivia", "monto_clp": 320000, "estado": "En validación"}
    ]
    return jsonify({"empresa": "FinLogix Austral SpA", "liquidaciones": datos}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
