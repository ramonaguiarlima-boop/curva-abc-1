
from flask import Flask, request, jsonify, send_from_directory, render_template
import pandas as pd
import tempfile, os, re

app = Flask(__name__, static_folder="static", template_folder="templates")
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

def s(v):
    if pd.isna(v): return ""
    return str(v).strip()

def norm(v):
    return re.sub(r"\s+", " ", s(v)).strip().upper()

def num(v):
    if pd.isna(v) or v == "": return 0.0
    if isinstance(v, (int,float)): return float(v)
    try:
        x=str(v).strip().replace(" ","")
        if "," in x and "." in x:
            x=x.replace(".","").replace(",",".")
        elif "," in x:
            x=x.replace(",",".")
        return float(x)
    except: return 0.0

def header_row(df):
    for i in range(min(8,len(df))):
        vals=[norm(x) for x in df.iloc[i].tolist()]
        if "CRM" in vals and any("MEDICO" in x for x in vals):
            return i
    return 2

def parse_sheet(path, category):
    df=pd.read_excel(path, sheet_name=category, header=None, engine="calamine")
    if df.empty: return []
    h=header_row(df)
    headers=df.iloc[h].tolist()
    row2=df.iloc[1].tolist() if len(df)>1 else []
    def idx_exact(name):
        t=norm(name)
        for i,v in enumerate(headers):
            if norm(v)==t: return i
        return -1
    iCRM=idx_exact("CRM"); iMed=idx_exact("Médico"); iEsp=idx_exact("Especialidade")
    iPot=idx_exact("Potencial"); iSetCRM=idx_exact("Setor CRM"); iSetBrick=idx_exact("Setor Brick")
    if iCRM<0:iCRM=0
    if iMed<0:iMed=1
    if iEsp<0:iEsp=2
    if category=="Adorlan":
        if iPot<0:iPot=7
        if iSetCRM<0:iSetCRM=9
        if iSetBrick<0:iSetBrick=10
    else:
        if iPot<0:iPot=9
        if iSetCRM<0:iSetCRM=10
        if iSetBrick<0:iSetBrick=11

    market_start=-1
    for i,v in enumerate(row2):
        if "MERCADO" in norm(v):
            market_start=i; break
    if market_start<0: market_start=12

    months=("MAI","JUN","JUL")
    market_cols=[]
    for i in range(market_start,len(headers)):
        if norm(headers[i])[:3] in months:
            market_cols.append(i)
        if len(market_cols)==3: break
    if len(market_cols)<3: market_cols=[market_start,market_start+1,market_start+2]

    brands=[]
    seen=set()
    for i,v in enumerate(row2):
        name=s(v)
        if not name or "MERCADO" in norm(name) or norm(name) in seen: continue
        if i+2 < len(headers) and [norm(headers[i+k])[:3] for k in range(3)] == list(months):
            brands.append((name,i)); seen.add(norm(name))

    out=[]
    for r in range(h+1,len(df)):
        row=df.iloc[r].tolist()
        crm=s(row[iCRM] if iCRM<len(row) else "")
        if not crm: continue
        market=[num(row[c] if c<len(row) else 0) for c in market_cols]
        brand_obj={}
        for name,start in brands:
            brand_obj[name]=[num(row[start+k] if start+k<len(row) else 0) for k in range(3)]
        out.append({
            "crm":crm,"medico":s(row[iMed] if iMed<len(row) else ""),
            "especialidade":s(row[iEsp] if iEsp<len(row) else ""),
            "potencial":s(row[iPot] if iPot<len(row) else "") or "Não informado",
            "setorCRM":s(row[iSetCRM] if iSetCRM<len(row) else "") or "Não informado",
            "setorBrick":s(row[iSetBrick] if iSetBrick<len(row) else "") or "Não informado",
            "categoria":category,"market":market,"brands":brand_obj
        })
    return out

def get_period(path):
    for cat in ("Adorlan","Palexis"):
        df=pd.read_excel(path,sheet_name=cat,header=None,engine="calamine",nrows=1)
        vals=[s(x) for x in df.iloc[0].tolist() if s(x)]
        if vals: return " — ".join(vals)
    return "Período não identificado"

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/upload")
def upload():
    f=request.files.get("file")
    if not f: return jsonify({"error":"Nenhum arquivo enviado."}),400
    name=f.filename or ""
    if not name.lower().endswith((".xlsb",".xlsx")):
        return jsonify({"error":"Envie um arquivo XLSB ou XLSX."}),400
    tmp=tempfile.NamedTemporaryFile(delete=False,suffix=os.path.splitext(name)[1])
    try:
        f.save(tmp.name); tmp.close()
        data=parse_sheet(tmp.name,"Adorlan")+parse_sheet(tmp.name,"Palexis")
        if not data: return jsonify({"error":"Nenhum registro encontrado."}),400
        return jsonify({"period":get_period(tmp.name),"filename":name,"rows":data})
    except Exception as e:
        return jsonify({"error":str(e)}),500
    finally:
        try: os.unlink(tmp.name)
        except: pass

if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
