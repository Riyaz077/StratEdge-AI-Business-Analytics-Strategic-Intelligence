import io
def csv_bytes(df): return df.to_csv(index=False).encode("utf-8")
def excel_bytes(df):
    b=io.BytesIO()
    with __import__("pandas").ExcelWriter(b,engine="openpyxl") as w: df.to_excel(w,index=False)
    return b.getvalue()
