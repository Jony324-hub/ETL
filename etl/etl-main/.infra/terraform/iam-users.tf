module "data_etl_store_user" {
  source  = "git::https://github.com/compasspathways/terraform-aws-compass-iam-user.git?ref=v1.0.3"
  name    = "data_etl_store_user"
  policies = [
    aws_iam_policy.data_etl_store_s3_policy_rw.arn,
    aws_iam_policy.org_role_access.arn
  ]
}

resource "aws_iam_user_login_profile" "data_etl_store_user" {
  user = "data_etl_store_user"
}
