# src/analytics/sales_ingestor.py
import os
import pandas as pd
from datetime import datetime, time
from sqlalchemy.orm import Session
from src.db.database import SessionLocal
from src.db.models import SalesTransaction
from src.core.logger import setup_logger

logger = setup_logger("sales_ingestor")

class SalesIngestor:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.db: Session = SessionLocal()

    def clean_and_ingest(self):
        if not os.path.exists(self.csv_path):
            logger.error(f"❌ Sales CSV not found at: {self.csv_path}")
            logger.info("Please copy your hackathon sales CSV into the data/ folder and rename it to 'sales.csv'")
            return

        logger.info(f"📂 Loading sales data from {self.csv_path}...")
        
        try:
            # low_memory=False prevents Pandas from guessing column types and crashing on mixed data
            df = pd.read_csv(self.csv_path, low_memory=False)
            logger.info(f"📊 Found {len(df)} raw rows in the CSV.")
            
            # --- Data Cleaning ---
            # 1. Fill missing numeric values with 0
            numeric_cols = ['tax', 'qty', 'GMV', 'NMV', 'coupon_amount', 'item_promotion', 
                            'amt_without_gwp', 'total_amount', 'tax_m', 'taxable_amt', 'tax_amt']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)

            # 2. Fill missing strings with "UNKNOWN" or empty string
            string_cols = ['coupon_code', 'offer_name', 'discount_code', 'invoice_type', 
                           'return_id', 'customer_name', 'dep_name', 'sub_category', 
                           'brand_type', 'hsn_code', 'employee_code', 'salesperson_name', 
                           'pb_eb_sale', 'week_assigned']
            for col in string_cols:
                if col in df.columns:
                    df[col] = df[col].astype(str).replace('nan', '')

            # 3. Clean Dates and Times
            # Convert 'order_date' to actual Date objects
            if 'order_date' in df.columns:
                df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce').dt.date
            
            # Ensure 'order_time' is a valid Time object
            if 'order_time' in df.columns:
                # If time parsing fails, default to midnight
                df['order_time'] = pd.to_datetime(df['order_time'], format='%H:%M:%S', errors='coerce').dt.time
                df['order_time'] = df['order_time'].fillna(time(0, 0))

            logger.info("🧹 Data cleaned successfully. Preparing database models...")

            # Clear existing data so we don't duplicate on multiple runs
            logger.info("Clearing old sales data to ensure a fresh sync...")
            self.db.query(SalesTransaction).delete()
            self.db.commit()

            transactions_to_insert = []
            
            for index, row in df.iterrows():
                # Map the pandas row to our strict SQLAlchemy model from Phase 3
                txn = SalesTransaction(
                    order_id=str(row.get('order_id', f'UNK_{index}')),
                    coupon_code=row.get('coupon_code'),
                    offer_name=row.get('offer_name'),
                    discount_code=row.get('discount_code'),
                    invoice_number=str(row.get('invoice_number', f'INV_{index}')),
                    invoice_type=row.get('invoice_type'),
                    order_date=row.get('order_date', datetime.today().date()),
                    order_time=row.get('order_time'),
                    return_id=row.get('return_id'),
                    store_id=str(row.get('store_id', 'PURPLLE_01')),
                    store_name=str(row.get('store_name', 'Main Store')),
                    city=str(row.get('city', 'Unknown')),
                    customer_name=row.get('customer_name'),
                    sku=str(row.get('sku', 'UNKNOWN')),
                    product_id=str(row.get('product_id', 'UNKNOWN')),
                    brand_name=str(row.get('brand_name', 'UNKNOWN')),
                    dep_name=row.get('dep_name'),
                    sub_category=row.get('sub_category'),
                    brand_type=row.get('brand_type'),
                    tax=float(row.get('tax', 0.0)),
                    hsn_code=row.get('hsn_code'),
                    salesperson_id=str(row.get('salesperson_id', 'UNKNOWN')),
                    employee_code=row.get('employee_code'),
                    salesperson_name=row.get('salesperson_name'),
                    qty=int(row.get('qty', 1)),
                    gmv=float(row.get('GMV', 0.0)),
                    nmv=float(row.get('NMV', 0.0)),
                    coupon_amount=float(row.get('coupon_amount', 0.0)),
                    item_promotion=float(row.get('item_promotion', 0.0)),
                    amt_without_gwp=float(row.get('amt_without_gwp', 0.0)),
                    total_amount=float(row.get('total_amount', 0.0)),
                    pb_eb_sale=row.get('pb_eb_sale'),
                    week_assigned=row.get('week_assigned'),
                    tax_m=float(row.get('tax_m', 0.0)),
                    taxable_amt=float(row.get('taxable_amt', 0.0)),
                    tax_amt=float(row.get('tax_amt', 0.0))
                )
                transactions_to_insert.append(txn)

            logger.info("💾 Injecting data into PostgreSQL...")
            self.db.bulk_save_objects(transactions_to_insert)
            self.db.commit()
            
            logger.info(f"✅ Successfully injected {len(transactions_to_insert)} sales records!")
            
        except Exception as e:
            logger.error(f"Failed during ingestion: {str(e)}")
            self.db.rollback()
        finally:
            self.db.close()

if __name__ == "__main__":
    # Point this to whatever you named your hackathon CSV file!
    target_csv = "data/sales.csv" 
    ingestor = SalesIngestor(target_csv)
    ingestor.clean_and_ingest()