# CloudCompress
AWS-powered image compression platform. Users upload a JPG or PNG, choose a target size, and receive a temporary download link by email.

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
  C --> N[SNS alert email]

```

## AWS services
| Service | Use |
|---|---|
| EC2, VPC | Website hosting with nginx |
| IAM | Separate roles for each Lambda |
| S3 | Private upload and output buckets |
| Lambda | Upload link and compression (Pillow layer) |
| API Gateway | `POST /upload` |
| DynamoDB | Image records |
| SES | Download link email |
| CloudWatch, SNS | Logs and error alarm |

## Setup and security
- MFA and budget alert

- VPC with one public subnet, and a security group
- Private S3 buckets for uploads and output
- Least-privilege IAM roles for Lambda
- SES email verification

## Code
- `index.html`: website
- `lambda/cc_upload.py`: creates the presigned URL
- `lambda/cc_compress.py`: compresses, records and emails

## Environment variables
- `cc-upload`: `UPLOAD_BUCKET`
- `cc-compress`: `OUTPUT_BUCKET`, `TABLE_NAME`, `SENDER_EMAIL`

## Testing
JPG and PNG compression, file size and type checks, empty email check, and a fake image that triggered the CloudWatch alarm.


## Challenges
- AWS account activation delay: waited for activation.
- Cost Explorer not ready on new account: created the budget without the credit filter.
- CloudShell unavailable during account verification: built the Pillow layer on EC2.
- CORS error: configured CORS and served the page over HTTP.
- Lambda indentation error: found it in CloudWatch logs.
- Emails from a university address failed: used a verified Gmail address.

## Limitations
- SES sandbox sends only to verified addresses.
- The website uses HTTP and has no login.
- The target size is a maximum, not an exact size.
