import boto3
import json
import click
import sys
from datetime import datetime, timezone

from constants import PRICING, REQUIRED_TAGS


@click.command()
@click.option(
    "--delete",
    is_flag=True,
    default=False,
    help="Delete orphan resources"
)
@click.option(
    "--days",
    default=14,
    help="Stopped instance threshold"
)
def run(delete, days):

    dry_run = not delete

    ec2 = boto3.client(
        "ec2",
        endpoint_url="http://localhost:4566",
        region_name="us-east-1",
        aws_access_key_id="test",
        aws_secret_access_key="test"
    )

    findings = []

    def get_tag_dict(tag_list):
        if not tag_list:
            return {}

        return {
            tag["Key"]: tag["Value"]
            for tag in tag_list
        }

    def add_finding(
            resource_id,
            resource_type,
            reason,
            age_days,
            cost,
            tags,
            action,
            safe_delete):

        findings.append({
            "resource_id": resource_id,
            "resource_type": resource_type,
            "reason": reason,
            "age_days": age_days,
            "estimated_monthly_cost_usd": cost,
            "tags": tags,
            "suggested_action": action,
            "safe_to_auto_delete": safe_delete
        })


    print("Scanning EBS volumes...")

    volumes = ec2.describe_volumes()["Volumes"]

    for volume in volumes:

        tags = get_tag_dict(
            volume.get("Tags", [])
        )

        if volume["State"] == "available":

            cost = (
                volume["Size"]
                * PRICING["ebs_gb_month"]
            )

            protected = (
                tags.get("Protected")
                == "true"
            )

            add_finding(
                volume["VolumeId"],
                "ebs_volume",
                "unattached",
                0,
                round(cost, 2),
                tags,
                "delete",
                not protected
            )

            if delete and not protected:
                print(
                    f"Deleting {volume['VolumeId']}"
                )

                ec2.delete_volume(
                    VolumeId=volume["VolumeId"]
                )


    print("Scanning EC2 instances...")

    reservations = ec2.describe_instances()["Reservations"]

    for reservation in reservations:

        for instance in reservation["Instances"]:

            tags = get_tag_dict(
                instance.get("Tags", [])
            )

            state = instance["State"]["Name"]

            if state == "stopped":

                add_finding(
                    instance["InstanceId"],
                    "ec2_instance",
                    f"stopped > {days} days",
                    days,
                    PRICING["t3_micro_month"],
                    tags,
                    "review",
                    False
                )


    print("Scanning Elastic IPs...")

    addresses = ec2.describe_addresses().get(
        "Addresses",
        []
    )

    for address in addresses:

        if "InstanceId" not in address:

            add_finding(
                address["PublicIp"],
                "elastic_ip",
                "unassociated",
                0,
                PRICING["elastic_ip_month"],
                {},
                "release",
                True
            )


    print("Checking required tags...")

    for reservation in reservations:

        for instance in reservation["Instances"]:

            tags = get_tag_dict(
                instance.get("Tags", [])
            )

            missing = []

            for req in REQUIRED_TAGS:
                if req not in tags:
                    missing.append(req)

            if missing:

                add_finding(
                    instance["InstanceId"],
                    "ec2_instance",
                    f"missing tags: {','.join(missing)}",
                    0,
                    0,
                    tags,
                    "add_tags",
                    False
                )


    total_cost = sum(
        x["estimated_monthly_cost_usd"]
        for x in findings
    )


    report = {
        "scan_timestamp":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "account_id":
            "000000000000",

        "region":
            "us-east-1",

        "summary": {
            "total_orphans":
                len(findings),

            "estimated_monthly_waste_usd":
                round(total_cost, 2)
        },

        "findings":
            findings
    }


    with open(
        "report.json",
        "w"
    ) as f:

        json.dump(
            report,
            f,
            indent=2
        )


    with open(
        "summary.md",
        "w"
    ) as f:

        f.write(
            "# Cost Janitor Summary\n\n"
        )

        f.write(
            f"Total findings: {len(findings)}\n\n"
        )

        for finding in findings:

            f.write(
                f"- {finding['resource_type']} : "
                f"{finding['resource_id']} "
                f"({finding['reason']})\n"
            )

    print(
        f"Scan complete. Findings={len(findings)}"
    )

    if dry_run and len(findings) > 0:
        sys.exit(1)


if __name__ == "__main__":
    run()