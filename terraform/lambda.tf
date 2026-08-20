data "archive_file" "login" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/login"
  output_path = "${path.module}/build/login.zip"
}

data "archive_file" "upload_url" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/upload_url"
  output_path = "${path.module}/build/upload_url.zip"
}

data "archive_file" "download_url" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda/download_url"
  output_path = "${path.module}/build/download_url.zip"
}

resource "aws_lambda_function" "login" {
  function_name    = "${local.name_prefix}-login"
  role              = aws_iam_role.lambda_exec.arn
  handler           = "handler.handler"
  runtime           = "python3.12"
  timeout           = 10
  filename          = data.archive_file.login.output_path
  source_code_hash  = data.archive_file.login.output_base64sha256

  environment {
    variables = {
      APP_SECRET_ID = aws_secretsmanager_secret.app_secret.id
    }
  }
}

resource "aws_lambda_function" "upload_url" {
  function_name    = "${local.name_prefix}-upload-url"
  role              = aws_iam_role.lambda_exec.arn
  handler           = "handler.handler"
  runtime           = "python3.12"
  timeout           = 10
  filename          = data.archive_file.upload_url.output_path
  source_code_hash  = data.archive_file.upload_url.output_base64sha256

  environment {
    variables = {
      APP_SECRET_ID = aws_secretsmanager_secret.app_secret.id
      BUCKET_NAME   = aws_s3_bucket.files.id
      TABLE_NAME    = aws_dynamodb_table.files.name
    }
  }
}

resource "aws_lambda_function" "download_url" {
  function_name    = "${local.name_prefix}-download-url"
  role              = aws_iam_role.lambda_exec.arn
  handler           = "handler.handler"
  runtime           = "python3.12"
  timeout           = 10
  filename          = data.archive_file.download_url.output_path
  source_code_hash  = data.archive_file.download_url.output_base64sha256

  environment {
    variables = {
      APP_SECRET_ID = aws_secretsmanager_secret.app_secret.id
      BUCKET_NAME   = aws_s3_bucket.files.id
      TABLE_NAME    = aws_dynamodb_table.files.name
    }
  }
}
