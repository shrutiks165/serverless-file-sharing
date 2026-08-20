variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Prefix used for naming all resources"
  type        = string
  default     = "file-sharing"
}

variable "demo_username" {
  description = "Hardcoded demo username stored in Secrets Manager"
  type        = string
  default     = "admin"
}

variable "demo_password" {
  description = "Hardcoded demo password stored in Secrets Manager"
  type        = string
  default     = "changeme123"
  sensitive   = true
}
