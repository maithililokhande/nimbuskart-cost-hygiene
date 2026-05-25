# Approximate pricing references:
# EBS gp3: https://aws.amazon.com/ebs/pricing/
# Elastic IP: https://aws.amazon.com/ec2/pricing/on-demand/

PRICING = {
    "ebs_gb_month": 0.08,
    "elastic_ip_month": 3.65,
    "t3_micro_month": 7.50
}

REQUIRED_TAGS = [
    "Project",
    "Environment",
    "Owner"
]