module "data_etl_store_s3_bucket" {
  source      = "git::https://github.com/compasspathways/terraform-aws-compass-s3.git?ref=v1.0.2"
  bucket_name = "data-etl-store"
}
