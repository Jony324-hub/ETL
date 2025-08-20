resource "aws_iam_policy" "data_etl_store_s3_policy_rw" {
  name   = "DataETLStoreS3WriteAccess"
  policy = data.aws_iam_policy_document.data_etl_store_s3_policy_document_rw.json
}

resource "aws_iam_policy" "org_role_access" {
  name   = "DataETLOrgRoleAccess"
  policy = data.aws_iam_policy_document.org_role_access.json
}
