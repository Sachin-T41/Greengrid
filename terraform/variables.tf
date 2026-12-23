variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Project tag and resource name prefix"
  type        = string
  default     = "GreenGrid"
}

variable "environment" {
  description = "Environment tag"
  type        = string
  default     = "Training"
}

variable "team_name" {
  description = "Team tag"
  type        = string
  default     = "Team03"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the public subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "key_name" {
  description = "Name of an existing EC2 key pair"
  type        = string
}

variable "admin_cidr" {
  description = "Approved public CIDR permitted to access SSH on port 22"
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0))
    error_message = "admin_cidr must be a valid IPv4 CIDR, for example 203.0.113.10/32."
  }
}

variable "bucket_prefix" {
  description = "Lowercase prefix for the globally unique S3 bucket name"
  type        = string
  default     = "greengrid-energy"

  validation {
    condition     = length(var.bucket_prefix) >= 3 && length(var.bucket_prefix) <= 40 && can(regex("^[a-z0-9][a-z0-9-]*[a-z0-9]$", var.bucket_prefix))
    error_message = "bucket_prefix must be 3-40 lowercase letters, numbers, or hyphens."
  }
}
