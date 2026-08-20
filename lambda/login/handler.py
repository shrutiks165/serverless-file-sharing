import json
import os
import boto3
from jwt_helper import create_jwt

secrets_client = boto3.client("secretsmanager")
SECRET_ID = os.environ["APP_SECRET_ID"]

_secret_cache = None


def _get_secret():
    global _secret_cache
    if _secret_cache is None:
        resp = secrets_client.get_secret_value(SecretId=SECRET_ID)
        _secret_cache = json.loads(resp["SecretString"])
    return _secret_cache


def _response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})

    username = body.get("username")
    password = body.get("password")

    if not username or not password:
        return _response(400, {"error": "username and password are required"})

    secret = _get_secret()
    users = secret.get("users", {})

    if users.get(username) != password:
        return _response(401, {"error": "Invalid credentials"})

    token = create_jwt(
        payload={"sub": username},
        secret=secret["jwt_secret"],
        expires_in_seconds=3600,
    )

    return _response(200, {"token": token, "expires_in": 3600})
