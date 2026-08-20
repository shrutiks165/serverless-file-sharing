# Serverless Secure File-Sharing Service

A serverless REST API (AWS Lambda + API Gateway) that issues short-lived,
pre-signed S3 URLs for file upload/download. No public S3 access, JWT auth,
secrets stored in Secrets Manager, least-privilege IAM, fully defined in
Terraform.

## Architecture
- **API Gateway (HTTP API)** — `POST /login`, `POST /files/upload-url`, `GET /files/{file_id}/download-url`
- **Lambda (Python 3.12)** — 3 functions: `login`, `upload_url`, `download_url`
- **S3** — private bucket, accessed only via pre-signed URLs
- **DynamoDB** — file metadata (`file_id`, `owner`, `filename`, `s3_key`, `upload_time`)
- **Secrets Manager** — one secret holding the JWT signing key + a demo user/password
- **IAM** — Lambda role scoped only to the exact bucket, table, and secret it needs

JWT is implemented manually with `hmac`/`hashlib` (HS256) — no external
libraries or Lambda layers needed, keeping deployment simple.

## Prerequisites
- Terraform >= 1.5
- AWS CLI configured (`aws configure`) with a non-root IAM user
- Python 3.12 (for local testing only — Lambda packaging needs no pip install)

## Deploy

```bash
cd terraform
terraform init
terraform apply
```

Note the outputs: `api_base_url`, `demo_username`, etc. Demo password
defaults to `changeme123` (set via `-var="demo_password=..."` to override).

## Test it

**1. Login to get a JWT:**
```bash
curl -X POST https://<api_base_url>/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"changeme123"}'
```
Copy the `token` from the response.

**2. Request an upload URL:**
```bash
curl -X POST https://<api_base_url>/files/upload-url \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"filename":"test.txt"}'
```
Response gives `file_id` and `upload_url`.

**3. Upload the actual file to the pre-signed URL:**
```bash
curl -X PUT "<upload_url>" --data-binary "@test.txt"
```

**4. Request a download URL:**
```bash
curl https://<api_base_url>/files/<file_id>/download-url \
  -H "Authorization: Bearer <token>"
```
Response gives a `download_url` — open it in a browser or `curl` it to fetch the file.

## Clean up

```bash
cd terraform
terraform destroy
```

## Project structure
```
serverless-file-sharing/
├── terraform/         # all infrastructure as code
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── s3.tf
│   ├── dynamodb.tf
│   ├── secrets.tf
│   ├── iam.tf
│   ├── lambda.tf
│   └── apigateway.tf
└── lambda/
    ├── login/
    ├── upload_url/
    └── download_url/
```
