data "aws_iam_policy_document" "data_etl_store_s3_policy_document_rw" {

  statement {
    effect = "Allow"
    actions = [
      "s3:*"
    ]
    resources = ["arn:aws:s3:::data-etl-store",
      "arn:aws:s3:::data-etl-store/*"
    ]
  }
}

data "aws_iam_policy_document" "org_role_access" {
  statement {
    effect    = "Allow"
    actions   = ["sts:AssumeRole", "sts:TagSession"]
    resources = ["arn:aws:iam::527451743096:role/ssoadmin_readonly"]
  }
}
