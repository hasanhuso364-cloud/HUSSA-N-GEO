


import os
import secrets
from datetime import datetime
from collections import deque
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

ADMIN_KEY = os.environ.get("ADMIN_KEY", "")
supporters = []
notifications = deque(maxlen=100)
next_id = 1

HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HUSSAIN GEO</title>
<style>
body {
    background:#080b0a;
    color:#00ff88;
    font-family:Arial;
    text-align:center;
    padding:35px 15px;
}
.container {
    max-width:450px;
    margin:auto;
    padding:25px;
    border:1px solid #00ff8844;
    border-radius:15px;
    background:#101613;
}
button {
    background:#00ff88;
    color:#001b0e;
    border:0;
    padding:15px 25px;
    border-radius:9px;
    font-size:16px;
    font-weight:bold;
    cursor:pointer;
}
p {color:#ccc;line-height:1.6}
.item {
    background:#18231d;
    padding:12px;
    margin:8px 0;
    border-radius:8px;
    color:white;
}
</style>
</head>
<body>
<div class="container">
<h1>HUSSAIN GEO</h1>
<p>Destek olmak için butona basabilirsin.</p>
<p>Konumun yalnızca butona basıp tarayıcı izni verirsen gönderilir.</p>
<button onclick="support()">DESTEK OL</button>
<div id="status">Henüz işlem yapılmadı.</div>
<h3>DESTEK OLANLAR</h3>
<div id="list">Henüz destekçi yok.</div>
</div>

<script>
function support(){
    const status=document.getElementById("status");
    if(!navigator.geolocation){
        status.textContent="Konum özelliği desteklenmiyor.";
        return;
    }
    status.textContent="Konum izni bekleniyor...";
    navigator.geolocation.getCurrentPosition(async p=>{
        try{
            const r=await fetch("/konum",{
                method:"POST",
                headers:{"Content-Type":"application/json"},
                body:JSON.stringify({
                    latitude:p.coords.latitude,
                    longitude:p.coords.longitude,
                    accuracy:p.coords.accuracy
                })
            });
            const d=await r.json();
            status.textContent=d.message;
            loadSupporters();
        }catch(e){
            status.textContent="Sunucu hatası.";
        }
    },()=>{
        status.textContent="Konum izni verilmedi veya konum alınamadı.";
    });
}
async function loadSupporters(){
    try{
        const r=await fetch("/destekleyenler");
        const data=await r.json();
        document.getElementById("list").innerHTML=
        data.map(x=>'<div class="item">'+x+'</div>').join("") ||
        "Henüz destekçi yok.";
    }catch(e){}
}
loadSupporters();
setInterval(loadSupporters,10000);
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/konum", methods=["POST"])
def konum():
    global next_id
    data = request.get_json(silent=True) or {}

    try:
        lat = float(data["latitude"])
        lon = float(data["longitude"])
        accuracy = float(data["accuracy"])

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return jsonify(message="Geçersiz konum."), 400

        now = datetime.now().isoformat()

        supporters.append(f"Destekçi {len(supporters)+1}")

        notifications.append({
            "id": next_id,
            "latitude": lat,
            "longitude": lon,
            "accuracy": accuracy,
            "time": now,
            "map": f"https://maps.google.com/?q={lat},{lon}"
        })
        next_id += 1

        print("Gönüllü konum paylaşımı alındı:", now)

        return jsonify(message="Teşekkürler! Desteğin alındı.")

    except (KeyError, TypeError, ValueError):
        return jsonify(message="Geçersiz veri."), 400

@app.route("/destekleyenler")
def destekleyenler():
    return jsonify(supporters)

@app.route("/bildirimler")
def bildirimler():
    if not ADMIN_KEY:
        return jsonify(error="Sunucu anahtarı ayarlanmamış."), 503

    supplied = request.headers.get("Authorization", "")
    expected = "Bearer " + ADMIN_KEY

    if not secrets.compare_digest(supplied, expected):
        return jsonify(error="Yetkisiz erişim."), 401

    return jsonify(list(notifications))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

