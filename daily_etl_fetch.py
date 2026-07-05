#!/usr/bin/env python3
import os, logging
from datetime import datetime
from dotenv import load_dotenv
import yfinance as yf
import pandas as pd
import boto3

# Configure logging
logging.basicConfig(format='%(asctime)s [%(levelname)s] %(message)s', level=logging.INFO)

# Load environment variables from .env
load_dotenv()  # loads AWS credentials etc. into os.environ:contentReference[oaicite:7]{index=7}

# AWS S3 configuration
aws_key = os.getenv('AWS_ACCESS_KEY_ID')
aws_secret = os.getenv('AWS_SECRET_ACCESS_KEY')
region = os.getenv('AWS_DEFAULT_REGION')
bucket_name = os.getenv('BUCKET_NAME')

# Initialize S3 client (boto3 will use the loaded AWS credentials)
s3_client = boto3.client('s3',
    aws_access_key_id=aws_key,
    aws_secret_access_key=aws_secret,
    region_name=region
)

# List of tickers/currencies/futures to fetch
assets = ["KO", "PG", "IBM", "JNJ", "XOM", "GBPUSD=X", "JPY=X", "GC=F", "CL=F", "HG=F"]
logging.info(f"Starting daily ETL fetch for {len(assets)} assets")

# Define date range: fetch the last trading day's data
end_date = datetime.now().strftime('%Y-%m-%d')
start_date = (datetime.now() - pd.Timedelta(days=1)).strftime('%Y-%m-%d')

for symbol in assets:
    logging.info(f"Fetching YF {symbol}")
    try:
        # Use yfinance to download recent data (1-day range)
        df = yf.download(symbol, start=start_date, end=end_date)
        if df.empty:
            logging.warning(f"No data for {symbol} on {start_date}")
            continue
        df.reset_index(inplace=True)
        df['Ticker'] = symbol

        # Save to local Parquet file
        local_file = f"{symbol}_{start_date}.parquet"
        df.to_parquet(local_file, engine='pyarrow')  # requires pyarrow:contentReference[oaicite:8]{index=8}

        # Upload the Parquet file to S3 under bucket/daily/{symbol}/
        s3_key = f"daily/{symbol}/{symbol}_{start_date}.parquet"
        s3_client.upload_file(local_file, bucket_name, s3_key)
        logging.info(f"Uploaded {symbol} data to s3://{bucket_name}/{s3_key}")
    except Exception as e:
        logging.error(f"Failed to fetch or upload {symbol}: {e}")

logging.info("ETL run complete.")
