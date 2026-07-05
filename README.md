# Investing ETL

Automated stock market data ETL pipeline. Fetches, transforms, and stores financial data.

## Data Sources
- Stock prices (IBM, JNJ, XOM, KO, PG)
- Commodity futures (GC=F, CL=F, HG=F)
- Forex pairs (JPY=X, GBPUSD=X)

## Usage
```bash
python daily_etl_fetch.py
```

Data stored in Parquet format for efficient analysis.

