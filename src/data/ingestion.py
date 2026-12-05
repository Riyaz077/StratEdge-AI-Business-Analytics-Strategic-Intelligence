import io, json, sqlite3, zipfile
import pandas as pd
from pathlib import Path

SUPPORTED = ["csv","xlsx","xls","json","parquet","txt","xml","zip","sqlite","db"]

def _read_bytes(name, raw, sheet_name=None, delimiter=None, zip_member=None):
    ext=Path(name).suffix.lower().lstrip(".")
    if ext=="csv": return pd.read_csv(io.BytesIO(raw))
    if ext in ("xlsx","xls"): return pd.read_excel(io.BytesIO(raw),sheet_name=sheet_name or 0)
    if ext=="json":
        try: return pd.read_json(io.BytesIO(raw))
        except ValueError: return pd.read_json(io.BytesIO(raw),lines=True)
    if ext=="parquet": return pd.read_parquet(io.BytesIO(raw))
    if ext=="txt": return pd.read_csv(io.BytesIO(raw),sep=delimiter or None,engine="python")
    if ext=="xml": return pd.read_xml(io.BytesIO(raw))
    if ext in ("sqlite","db"):
        con=sqlite3.connect(":memory:")
        # Import a SQLite database via temporary in-memory backup.
        import tempfile, os
        fd,path=tempfile.mkstemp(suffix=".db"); os.close(fd)
        try:
            open(path,"wb").write(raw)
            src=sqlite3.connect(path); src.backup(con); src.close()
            tables=pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table'",con)
            if tables.empty: raise ValueError("No tables found in SQLite database.")
            table=tables.iloc[0,0]
            return pd.read_sql_query(f'SELECT * FROM "{table}"',con)
        finally:
            con.close(); os.remove(path)
    if ext=="zip":
        z=zipfile.ZipFile(io.BytesIO(raw))
        members=[m for m in z.namelist() if Path(m).suffix.lower().lstrip(".") in SUPPORTED and not m.endswith("/")]
        if not members: raise ValueError("ZIP contains no supported tabular files.")
        member=zip_member if zip_member in members else members[0]
        return _read_bytes(member,z.read(member),sheet_name,delimiter)
    raise ValueError(f"Unsupported file format: .{ext}")

def load_uploaded_file(uploaded, sheet_name=None, delimiter=None, zip_member=None):
    return _read_bytes(uploaded.name, uploaded.getvalue(), sheet_name, delimiter, zip_member)

def profile_dataframe(df):
    rows=[]
    for c in df.columns:
        s=df[c]
        rows.append({"column":str(c),"dtype":str(s.dtype),"missing":int(s.isna().sum()),
          "missing_pct":round(float(s.isna().mean()*100),2),"unique":int(s.nunique(dropna=True)),
          "sample":str(s.dropna().iloc[0])[:80] if s.notna().any() else ""})
    completeness=100*(1-float(df.isna().sum().sum())/max(1,df.size))
    return {"rows":len(df),"columns":len(df.columns),"duplicates":int(df.duplicated().sum()),
      "completeness":round(completeness,2),"profile":pd.DataFrame(rows)}
