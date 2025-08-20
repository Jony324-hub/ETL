import logging
import sys
from datetime import datetime
from typing import Iterator, Dict

import boto3
from botocore.exceptions import ClientError

from fetchers.fetcher import Fetcher

logger = logging.getLogger("aws_sso_permissions_fetcher")
logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stderr)])


class AWSSSOPermissionsFetcher(Fetcher):
    def __init__(self, params: dict):
        super().__init__()
        self.role_arn = params.get("role_arn")
        self.aws_region = params.get("aws_region", "eu-west-2")
        if not self.role_arn:
            logger.error("ROLE_ARN must be provided in the fetcher parameters.")
            raise ValueError("ROLE_ARN is required.")

    def require_envs(self) -> Dict[str, str]:
        return {"ROLE_ARN": "Role ARN for assuming IAM role"}

    def require_params(self) -> Dict[str, str]:
        return {"role_arn": "ARN of the IAM role to assume", "aws_region": "AWS region"}

    def cleanup(self):
        # No cleanup necessary for this fetcher
        pass

    def assume_role(self):
        sts_client = boto3.client("sts", region_name=self.aws_region)
        try:
            response = sts_client.assume_role(
                RoleArn=self.role_arn, RoleSessionName="PermissionReportSession", DurationSeconds=3600
            )
            credentials = response["Credentials"]
            return {
                "aws_access_key_id": credentials["AccessKeyId"],
                "aws_secret_access_key": credentials["SecretAccessKey"],
                "aws_session_token": credentials["SessionToken"],
            }
        except ClientError as e:
            logger.error(f"Error assuming role {self.role_arn}: {e}")
            raise

    def fetch(self, from_date: datetime, to_date: datetime) -> Iterator[dict]:
        logger.info(f"Assuming role: {self.role_arn}")
        creds = self.assume_role()
        logger.info("Role assumed successfully.")

        sso_admin_client = boto3.client(
            "sso-admin",
            region_name=self.aws_region,
            aws_access_key_id=creds["aws_access_key_id"],
            aws_secret_access_key=creds["aws_secret_access_key"],
            aws_session_token=creds["aws_session_token"],
        )

        organizations_client = boto3.client(
            "organizations",
            region_name=self.aws_region,
            aws_access_key_id=creds["aws_access_key_id"],
            aws_secret_access_key=creds["aws_secret_access_key"],
            aws_session_token=creds["aws_session_token"],
        )

        identity_store_client = boto3.client(
            "identitystore",
            region_name=self.aws_region,
            aws_access_key_id=creds["aws_access_key_id"],
            aws_secret_access_key=creds["aws_secret_access_key"],
            aws_session_token=creds["aws_session_token"],
        )

        logger.info("Retrieving AWS SSO Instance ARN...")
        try:
            instances_response = sso_admin_client.list_instances()
            instances = instances_response.get("Instances", [])
            if not instances:
                logger.info("No AWS SSO instances found.")
                return
            instance_arn = instances[0]["InstanceArn"]
            identity_store_id = instances[0]["IdentityStoreId"]
            logger.info(f"Found SSO Instance ARN: {instance_arn}")
            logger.info(f"Identity Store ID: {identity_store_id}")
        except ClientError as e:
            logger.error(f"Error listing SSO instances: {e}")
            return

        logger.info("Listing all Permission Sets...")
        permission_set_arns = []
        try:
            paginator = sso_admin_client.get_paginator("list_permission_sets")
            for page in paginator.paginate(InstanceArn=instance_arn):
                permission_set_arns.extend(page.get("PermissionSets", []))
            logger.info(f"Fetched {len(permission_set_arns)} permission sets.")
        except ClientError as e:
            logger.error(f"Error listing permission sets: {e}")
            return

        if not permission_set_arns:
            logger.info("No permission sets found.")
            return

        permission_set_names = {}

        for ps_arn in permission_set_arns:
            try:
                managed_policies = []
                paginator_policies = sso_admin_client.get_paginator("list_managed_policies_in_permission_set")
                for page in paginator_policies.paginate(InstanceArn=instance_arn, PermissionSetArn=ps_arn):
                    managed_policies.extend(page.get("AttachedManagedPolicies", []))

                describe_response = sso_admin_client.describe_permission_set(
                    InstanceArn=instance_arn, PermissionSetArn=ps_arn
                )
                permission_set_name = describe_response["PermissionSet"].get("Name")
                if permission_set_name:
                    permission_set_names[ps_arn] = permission_set_name
            except ClientError as e:
                logger.error(f"Error processing permission set {ps_arn}: {e}")

        logger.info(f"Identified {len(permission_set_arns)} permission sets.")

        # Step 5: List All AWS Accounts using Paginator
        logger.info("Listing all AWS Accounts...")
        accounts = []
        try:
            paginator_accounts = organizations_client.get_paginator("list_accounts")
            for page in paginator_accounts.paginate():
                accounts.extend(page.get("Accounts", []))
            logger.info(f"Fetched {len(accounts)} AWS accounts.")
        except ClientError as e:
            logger.error(f"Error listing AWS accounts: {e}")
            return

        if not accounts:
            logger.info("No AWS accounts found.")
            return

        logger.info("Retrieving account assignments for permission sets...")
        account_assignments = []
        for ps_arn in permission_set_arns:
            for account in accounts:
                account_id = account["Id"]
                try:
                    paginator_assignments = sso_admin_client.get_paginator("list_account_assignments")
                    for page in paginator_assignments.paginate(
                        InstanceArn=instance_arn, PermissionSetArn=ps_arn, AccountId=account_id
                    ):
                        assignments = page.get("AccountAssignments", [])
                        account_assignments.extend(assignments)
                except ClientError as e:
                    logger.error(f"Error fetching assignments for PermissionSet {ps_arn} and Account {account_id}: {e}")

        logger.info(f"Fetched {len(account_assignments)} account assignments for permission sets.")

        if not account_assignments:
            logger.info("No assignments found.")
            return

        logger.info("Fetching account assignment creation dates...")
        creation_dates = {}
        try:
            paginator_creation = sso_admin_client.get_paginator("list_account_assignment_creation_status")
            for page in paginator_creation.paginate(InstanceArn=instance_arn):
                for status in page.get("AccountAssignmentsCreationStatus", []):
                    request_id = status.get("RequestId")
                    if request_id:
                        describe_response = sso_admin_client.describe_account_assignment_creation_status(
                            InstanceArn=instance_arn, AccountAssignmentCreationRequestId=request_id
                        )
                        creation_status = describe_response.get("AccountAssignmentCreationStatus")
                        if creation_status and "CreatedDate" in creation_status:
                            key = f"{creation_status.get('PermissionSetArn')}-{creation_status.get('PrincipalId')}-{creation_status.get('TargetId')}"
                            creation_dates[key] = creation_status["CreatedDate"].isoformat()
        except ClientError as e:
            logger.error(f"Error fetching account assignment creation dates: {e}")

        logger.debug(f"Creation Dates: {creation_dates}")

        logger.info("Fetching principal details (Users and Groups)...")
        users = []
        groups = []

        try:
            paginator_users = identity_store_client.get_paginator("list_users")
            for page in paginator_users.paginate(IdentityStoreId=identity_store_id, MaxResults=50):
                users.extend(page.get("Users", []))
            logger.info(f"Fetched {len(users)} users.")
        except ClientError as e:
            logger.error(f"Error fetching users: {e}")

        # Fetch Groups
        try:
            paginator_groups = identity_store_client.get_paginator("list_groups")
            for page in paginator_groups.paginate(IdentityStoreId=identity_store_id, MaxResults=50):
                groups.extend(page.get("Groups", []))
            logger.info(f"Fetched {len(groups)} groups.")
        except ClientError as e:
            logger.error(f"Error fetching groups: {e}")

        # Debug: print user info fields
        # print(*users)

        user_name_map = {user["UserId"]: user.get("DisplayName", "") for user in users}
        user_email_map = {
            user["UserId"]: user.get("UserName", "") for user in users
        }  # all our UserNames are the user's emails
        group_map = {group["GroupId"]: group.get("DisplayName", "") for group in groups}

        logger.info("Aggregating assignments with principal details...")
        report_data = []
        for assignment in account_assignments:
            principal_id = assignment.get("PrincipalId")
            principal_type = assignment.get("PrincipalType")
            account_id = assignment.get("AccountId")
            permission_set_arn = assignment.get("PermissionSetArn")

            account = next((acc for acc in accounts if acc["Id"] == account_id), None)
            account_name = account["Name"] if account else "Unknown"

            if principal_type == "USER":
                principal_name = user_name_map.get(principal_id, "Unknown User")
                principal_email = user_email_map.get(principal_id, "unknown.email@example.com")
            elif principal_type == "GROUP":
                principal_name = group_map.get(principal_id, "Unknown Group")
                principal_email = "groups.have.no.email.field@example.com"
            else:
                principal_name = "Unknown Principal"
                principal_email = "unknown.email@example.com"

            key = f"{permission_set_arn}-{principal_id}-{account_id}"
            assignment_date = creation_dates.get(key, "N/A")

            permission_set_name = permission_set_names.get(permission_set_arn, "Unknown Permission Set")

            report_data.append(
                {
                    "account_id": account_id,
                    "account_name": account_name,
                    "principal_name": principal_name,
                    "permission_set_name": permission_set_name,
                    "assignment_date": assignment_date,
                    "principal_email": principal_email,
                }
            )

        logger.info(f"Aggregated {len(report_data)} assignments.")

        if not report_data:
            logger.info("No assignments found after aggregation.")
            return

        for record in report_data:
            yield record
