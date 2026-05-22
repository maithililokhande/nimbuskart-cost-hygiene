variable "vpc_cidr" {}

variable "project" {}

variable "environment" {}

variable "owner" {}

variable "ssh_cidr" {
  default = "0.0.0.0/0"
}