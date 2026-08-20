resource "aws_dynamodb_table" "files" {
  name         = "${local.name_prefix}-files"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "file_id"

  attribute {
    name = "file_id"
    type = "S"
  }
}
