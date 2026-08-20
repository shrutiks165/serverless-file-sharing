resource "random_password" "jwt_secret" {
  length  = 48
  special = false
}

resource "aws_secretsmanager_secret" "app_secret" {
  name = "${local.name_prefix}-app-secret"
}

resource "aws_secretsmanager_secret_version" "app_secret" {
  secret_id = aws_secretsmanager_secret.app_secret.id
  secret_string = jsonencode({
    jwt_secret = random_password.jwt_secret.result
    users = {
      (var.demo_username) = var.demo_password
    }
  })
}
