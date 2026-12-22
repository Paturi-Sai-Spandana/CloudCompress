# CloudCompress
AWS-powered image compression platform.

## Architecture
```mermaid
flowchart LR
  U[User] --> E[EC2 website in VPC]
  U --> A[API Gateway] --> L1[Upload Lambda]
  L1 -- presigned URL --> U
  U -- upload --> S1[(S3 uploads)]
  S1 --> L2[Compress Lambda]
  L2 --> S2[(S3 output)]
  L2 --> D[(DynamoDB)]
  L2 --> M[SES email]
  L2 --> C[CloudWatch]
```


## Day 1: Setup
- MFA and budget alert
- VPC with one public subnet, and a security group
- Private S3 buckets for uploads and output
- Least-privilege IAM roles for Lambda
- SES email verification

## Challenges
- AWS account activation delay: waited for activation.
- Cost Explorer not ready on new account: created the budget without the credit filter.
