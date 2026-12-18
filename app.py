

from flask import Flask, render_template_string, request, jsonify
from datetime import datetime

app = Flask(__name__)
supporters = []

HTML = r"""
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HUSSAIN GEO</title>

<style>
*{box-sizing:border-box}
body{
    margin:0;
    background:#080b0a;
    color:#00ff88;
    font-family:Arial,sans-serif;
    text-align:center;
    padding:35px 15px;
}
.container{
    max-width:450px;
    margin:auto;
    padding:25px;
    border:1px solid #00ff8844;
    border-radius:15px;
    background:#101613;
}
h1{letter-spacing:3px}
p{color:#ccc;line-height:1.6}
button{
    background:#00ff88;
    color:#001b0e;
    border:0;
    padding:15px 25px;
    border-radius:9px;
    font-size:16px;
    font-weight:bold;
    cursor:pointer;
}
#status{margin:20px 0;color:#fff}
.supporters{
    margin-top:25px;
    border-top:1px solid #00ff8844;
    padding-top:15px;
}
.item{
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
    <p>Projeye destek olmak için butona basabilirsin.</p>

    <p>
    Konum izni verirsen konumun sunucuya gönderilir.
    İzin vermezsen konum bilgisi gönderilmez.
    </p>

    <button onclick="support()">DESTEK OL</button>

    <div id="status">Henüz işlem yapılmadı.</div>

    <div class="supporters">
        <h3>DESTEK OLANLAR</h3>
        <div id="list">Yükleniyor...</div>
    </div>
</div>

<script>
function support(){
    const status = document.getElementById("status");

    if(!navigator.geolocation){
        status.textContent = "Tarayıcı konum özelliğini desteklemiyor.";
        return;
    }

    status.textContent = "Konum izni bekleniyor...";

    navigator.geolocation.getCurrentPosition(async position=>{
        try{
            const response = await fetch("/konum",{
                method:"POST",
                headers:{"Content-Type":"application/json"},
                body:JSON.stringify({
                    latitude:position.coords.latitude,
                    longitude:position.coords.longitude,
                    accuracy:position.coords.accuracy
                })
            });

            const result = await response.json();
            status.textContent = result.message;
            loadSupporters();

        }catch(error){
            status.textContent = "Sunucuya ulaşılamadı.";
        }

    },error=>{
        status.textContent = "Konum alınamadı. İzin ayarlarını kontrol et.";
    },{
        enableHighAccuracy:true,
        timeout:15000
    });
}

async function loadSupporters(){
    try{
        const response = await fetch("/destekleyenler");
        const data = await response.json();

        document.getElementById("list").innerHTML =
            data.map(x=>`<div class="item">${x}</div>`).join("")
            || "Henüz destekçi yok.";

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
    data = request.get_json(silent=True) or {}

    try:
        lat = float(data["latitude"])
        lon = float(data["longitude"])
        accuracy = float(data["accuracy"])

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return jsonify(message="Geçersiz konum."), 400

        supporters.append(f"Destekçi {len(supporters)+1}")

        print("\nGönüllü konum paylaşımı:")
        print("Enlem:", lat)
        print("Boylam:", lon)
        print("Doğruluk:", accuracy, "metre")
        print("Harita:", f"https://maps.google.com/?q={lat},{lon}")
        print("Zaman:", datetime.now().isoformat())

        return jsonify(message="Teşekkürler! Desteğin alındı.")

    except (KeyError, TypeError, ValueError):
        return jsonify(message="Geçersiz veri."), 400

@app.route("/destekleyenler")
def destekleyenler():
    return jsonify(supporters)

