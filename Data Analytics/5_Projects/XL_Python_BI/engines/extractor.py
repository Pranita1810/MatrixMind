import polars as pl

class ExtractXL:
    def __init__(self):
        self.path = r"src\retail_store_sales.xlsx"

    def read_data(self):
        df = pl.read_excel(self.path)
        return df

instance = ExtractXL()
instance.read_data()