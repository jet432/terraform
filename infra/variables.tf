variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Used for naming all resources"
  type        = string
  default     = "student-employee-app-Jet3"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t2.micro"
}

variable "allowed_ssh_cidr" {
  description = "CIDR allowed to SSH into EC2 (recommend your public IP/32)"
  type        = string
  default     = "0.0.0.0/0"
}

