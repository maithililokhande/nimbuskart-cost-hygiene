## Overview
NimbusKart cost hygiene project using Terraform + LocalStack + a Cost Janitor automation tool. Infrastructure is provisioned locally and scanned for wasteful resources such as unattached EBS volumes, stopped EC2 instances, unused Elastic IPs, and resources missing required tags.

## How to run locally

```bash
git clone https://github.com/maithililokhande/nimbuskart-cost-hygiene.git
cd nimbuskart-cost-hygiene

docker run --rm -d -p 4566:4566 --name localstack localstack/localstack

pip install terraform-local

cd terraform
tflocal init
tflocal apply -auto-approve

cd ../janitor
pip install -r requirements.txt
python janitor.py --dry-run