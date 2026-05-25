terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  access_key = "test"
  secret_key = "test"
  region     = var.region

  s3_use_path_style = true

  endpoints {
    s3  = "http://localhost:4566"
    ec2 = "http://localhost:4566"
  }

  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
}

module "network" {
  source      = "./modules/network"
  vpc_cidr    = "10.20.0.0/16"
  project     = var.project
  environment = var.environment
  owner       = var.owner
  ssh_cidr    = var.ssh_cidr
}

resource "aws_instance" "web1" {
  ami           = "ami-test"
  instance_type = "t3.micro"
  subnet_id     = module.network.subnet_1_id

  vpc_security_group_ids = [module.network.security_group_id]

  tags = {
    Name        = "web-1"
    Project     = var.project
    Environment = var.environment
    Owner       = var.owner
    ManagedBy   = "terraform"
    Tier        = "web"
  }
}

resource "aws_instance" "web2" {
  ami           = "ami-test"
  instance_type = "t3.micro"
  subnet_id     = module.network.subnet_2_id

  vpc_security_group_ids = [module.network.security_group_id]

  tags = {
    Name        = "web-2"
    Project     = var.project
    Environment = var.environment
    Owner       = var.owner
    ManagedBy   = "terraform"
    Tier        = "web"
  }
}

resource "aws_ebs_volume" "orphan_volume" {
  availability_zone = "us-east-1a"
  size              = 10

  tags = {
    Name        = "orphan-ebs"
    Project     = var.project
    Environment = var.environment
    Owner       = var.owner
    ManagedBy   = "terraform"
  }
}

resource "aws_s3_bucket" "app_logs" {
  bucket = "nimbuskart-app-logs"

  tags = {
    Project     = var.project
    Environment = var.environment
    Owner       = var.owner
    ManagedBy   = "terraform"
  }
}

resource "aws_s3_bucket_versioning" "app_logs_versioning" {
  bucket = aws_s3_bucket.app_logs.id

  versioning_configuration {
    status = "Enabled"
  }
}

# LocalStack issue:
# lifecycle configuration occasionally hangs, so kept disabled
# and documented under Decisions & deviations

# resource "aws_s3_bucket_lifecycle_configuration" "app_logs_lifecycle" {
#   bucket = aws_s3_bucket.app_logs.id
#
#   rule {
#     id     = "expire-old-versions"
#     status = "Enabled"
#
#     filter {}
#
#     noncurrent_version_expiration {
#       noncurrent_days = 30
#     }
#   }
# }