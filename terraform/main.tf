provider "aws" {
  region = "us-east-1" # Required for full Bedrock availability
}

resource "random_id" "suffix" {
  byte_length = 4
}

# 1. S3 Bucket for RAG Source Files
resource "aws_s3_bucket" "kb_bucket" {
  bucket = "virtual-tech-docs-${random_id.suffix.hex}"
}

# 2. IAM Role for Lambda
resource "aws_iam_role" "lambda_role" {
  name = "virtual_tech_brain_role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole", Effect = "Allow", Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

# 3. Permissions Policy
resource "aws_iam_role_policy" "lambda_policy" {
  name = "virtual_tech_policy"
  role = aws_iam_role.lambda_role.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow",
        Action = [
          "bedrock:InvokeModel",
          "bedrock:Retrieve",
          "bedrock:RetrieveAndGenerate"
        ],
        Resource = "*"
      },
      {
        Effect = "Allow",
        Action = ["s3:GetObject", "s3:ListBucket"],
        Resource = [aws_s3_bucket.kb_bucket.arn, "${aws_s3_bucket.kb_bucket.arn}/*"]
      },
      {
        Effect = "Allow",
        Action = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"],
        Resource = "arn:aws:logs:*:*:*"
      }
    ]
  })
}

output "s3_bucket_name" {
  value = aws_s3_bucket.kb_bucket.id
}

output "lambda_role_arn" {
  value = aws_iam_role.lambda_role.arn
}