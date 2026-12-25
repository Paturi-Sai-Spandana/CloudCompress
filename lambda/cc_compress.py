import io, os, boto3
from datetime import datetime, timezone
from urllib.parse import unquote_plus
from PIL import Image, ImageOps

s3 = boto3.client("s3")
table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
ses = boto3.client("ses")
link_s3 = boto3.client("s3", region_name="ap-south-1",
                       endpoint_url="https://s3.ap-south-1.amazonaws.com")

def shrink(img, fmt, limit):
    if fmt == "PNG" and img.mode == "P":
        img = img.convert("RGBA")
    while True:
        for q in ([85, 70, 55, 40, 25] if fmt == "JPEG" else [None]):

            out = io.BytesIO()
            img.save(out, fmt, optimize=True, **({"quality": q} if q else {}))
            if out.tell() <= limit:
                return out.getvalue()
        if min(img.size) <= 50:
            return out.getvalue()
        img = img.resize((int(img.width * 0.85), max(1, int(img.height * 0.85))), Image.LANCZOS)

def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        obj = s3.get_object(Bucket=bucket, Key=key)
        data = obj["Body"].read()
        limit = int(obj["Metadata"].get("targetkb", "200")) * 1024


        img = Image.open(io.BytesIO(data))
        fmt = img.format
        if fmt not in ("JPEG", "PNG"):
            raise ValueError(f"Unsupported format: {fmt}")
        result = data if len(data) <= limit else shrink(ImageOps.exif_transpose(img), fmt, limit)

        s3.put_object(Bucket=os.environ["OUTPUT_BUCKET"], Key=key,
                      Body=result, ContentType=f"image/{fmt.lower()}")
        table.put_item(Item={
            "imageId": key,
            "email": obj["Metadata"].get("email", "unknown"),
            "originalBytes": len(data),
            "compressedBytes": len(result),
            "targetKB": limit // 1024,
            "status": "COMPLETED",
            "createdAt": datetime.now(timezone.utc).isoformat()

        })
        print(key, len(data), "->", len(result), "bytes, target", limit)

        email = obj["Metadata"].get("email")
        if email:
            url = link_s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": os.environ["OUTPUT_BUCKET"], "Key": key},
                ExpiresIn=3600)
            ses.send_email(
                Source=os.environ["SENDER_EMAIL"],
                Destination={"ToAddresses": [email]},
                Message={
                    "Subject": {"Data": "Your compressed image is ready"},
                    "Body": {"Text": {"Data": f"Original: {len(data) / 1024:.0f} KB\nCompressed: {len(result) / 1024:.0f} KB\n\nDownload (valid up to 1 hour):\n{url}"}}
                })

            print("Email sent")
