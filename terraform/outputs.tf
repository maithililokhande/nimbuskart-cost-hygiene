output "vpc_id" {
  value = module.network.vpc_id
}

output "subnet_1_id" {
  value = module.network.subnet_1_id
}

output "subnet_2_id" {
  value = module.network.subnet_2_id
}

output "bucket_name" {
  value = aws_s3_bucket.app_logs.bucket
}