import json
import os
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

    path_params = event.get("pathParameters") or {}
    file_id = path_params.get("file_id")
    if not file_id:
        return _response(400, {"error": "file_id is required in path"})

    item_resp = table.get_item(Key={"file_id": file_id})
    item = item_resp.get("Item")

    if not item:
        return _response(404, {"error": "File not found"})

    if item["owner"] != owner:
        return _response(403, {"error": "You do not own this file"})

    download_url = s3_client.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET_NAME, "Key": item["s3_key"]},
        ExpiresIn=300,
    )

    return _response(
        200,
        {"file_id": file_id, "filename": item["filename"], "download_url": download_url, "expires_in": 300},
    )
