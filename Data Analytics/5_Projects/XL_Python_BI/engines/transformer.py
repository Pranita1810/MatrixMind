from extractor import ExtractXL
import polars as pl

class Transformer:
    def __init__(self):
        self.instance = ExtractXL()
        self.main_df = self.instance.read_data()

    def format_fixer(self):
        return self.main_df.with_columns(
            pl.col("Transaction ID", "Customer ID", "Category", "Item",
                "Payment Method", "Location").cast(pl.String).str.strip_chars(),

            pl.col("Price Per Unit", "Total Spent").cast(pl.Decimal(18, 2), strict=False),
            pl.col("Quantity").cast(pl.Int64, strict=False),
            pl.col("Transaction Date").cast(pl.String).str.to_date("%d-%m-%Y", strict=False),
            pl.col("Discount Applied").cast(pl.String).str.to_lowercase()
            .replace_strict({"true": True, "false": False}, default=None))

    def data_cleaning(self):
        #Remove duplicates
        df = self.format_fixer().unique()

        #Fill null values
        df = df.with_columns(pl.col("Price Per Unit").fill_null(pl.col("Price Per Unit").mean()))
        df = df.with_columns(pl.col("Item").fill_null(pl.col("Item").drop_nulls().first().over("Category")))
        df = df.with_columns(pl.col("Quantity").fill_null(pl.col("Quantity").mean()))
        df = df.with_columns((pl.col("Price Per Unit") * pl.col("Quantity")).alias("Revenue"))
        df = df.with_columns(pl.col("Discount Applied").forward_fill())

        #Feature engineering
        df = df.with_columns(
        # Weekend
        (pl.col("Transaction Date").dt.weekday() >= 6)
        .alias("Is Weekend"),
        # Days between first and last purchase
        (
            pl.col("Transaction Date").max().over("Customer ID")
            - pl.col("Transaction Date").min().over("Customer ID")
        ).dt.total_days().alias("Customer Retention Days"),
        # Total spending per customer
        pl.col("Total Spent").sum().over("Customer ID")
        .alias("Customer Total Spending"))

        #Correlation
        df = df.with_columns(
        pl.corr("Price Per Unit", "Quantity", method="spearman")
        .alias("Price Quantity Correlation"),
        pl.corr(
            pl.col("Discount Applied").cast(pl.Int8),
            pl.col("Total Spent"),
            method="pearson"
        ).alias("Discount Spending Correlation"))

        return df


#EXTRACT DATA IN EXCEL FILE
class loader(Transformer):
    def get_clean():
        instance_ = Transformer()
        main_df = instance_.data_cleaning()
        return main_df

    def load_data():
        main_df = loader.get_clean()
        main_df.write_excel(
            r"src\reail_store_analysis.xlsx",
            worksheet="Cleaned data",
            autofit = True
        )

loader.load_data()
