import json
import os
import time
import uuid
import boto3
from jwt_helper import verify_jwt

AWS_REGION = os.environ.get("AWS_REGION", "ap-south-1")

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION,
    endpoint_url=f"https://s3.{AWS_REGION}.amazonaws.com",
)
dynamodb = boto3.resource("dynamodb")
secrets_client = boto3.client("secretsmanager")

BUCKET_NAME = os.environ["BUCKET_NAME"]
TABLE_NAME = os.environ["TABLE_NAME"]
SECRET_ID = os.environ["APP_SECRET_ID"]

table = dynamodb.Table(TABLE_NAME)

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


def _get_token(event):
    headers = event.get("headers") or {}
    auth_header = headers.get("authorization") or headers.get("Authorization") or ""
    if not auth_header.startswith("Bearer "):
        return None
    return auth_header.split(" ", 1)[1]


def handler(event, context):
    token = _get_token(event)
    if not token:
        return _response(401, {"error": "Missing bearer token"})

    secret = _get_secret()
    try:
        claims = verify_jwt(token, secret["jwt_secret"])
    except ValueError as e:
        return _response(401, {"error": str(e)})

    owner = claims["sub"]

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})

    filename = body.get("filename")
    if not filename:
        return _response(400, {"error": "filename is required"})

    file_id = str(uuid.uuid4())
    s3_key = f"{owner}/{file_id}_{filename}"

    upload_url = s3_client.generate_presigned_url(
        "put_object",
        Params={"Bucket": BUCKET_NAME, "Key": s3_key},
        ExpiresIn=300,
    )

    table.put_item(
        Item={
            "file_id": file_id,
            "owner": owner,
            "filename": filename,
            "s3_key": s3_key,
            "upload_time": int(time.time()),
        }
    )

    return _response(200, {"file_id": file_id, "upload_url": upload_url, "expires_in": 300})
