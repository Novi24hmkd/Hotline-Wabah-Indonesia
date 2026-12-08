import os
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Database Titik Puskesmas Seluruh Indonesia
DATABASE_PUSKESMAS = {
    "1": {
        "region": "Sumatera",
        "units": {
            "11": {"nama": "Puskesmas Rumbai (Pekanbaru)", "alamat": "Jl. Sekolah No. 54, Rumbai", "petugas": "dr. Rina (Dokter Jaga)"},
            "12": {"nama": "Puskesmas Medan Johor (Medan)", "alamat": "Jl. Karya Wisata No. 12", "petugas": "Ns. Budi (Perawat Jaga)"},
            "13": {"nama": "Puskesmas Andalas (Padang)", "alamat": "Jl. Andalas No. 45", "petugas": "dr. Tari (Dokter Jaga)"}
        }
    },
    "2": {
        "region": "Jawa & Bali",
        "units": {
            "21": {"nama": "Puskesmas Gambir (Jakarta Pusat)", "alamat": "Jl. Tanah Abang I No. 10", "petugas": "dr. Hendra (Dokter Jaga)"},
            "22": {"nama": "Puskesmas Sukajadi (Bandung)", "alamat": "Jl. Sukajadi No. 149", "petugas": "Bidan Sari (Petugas Jaga)"},
            "23": {"nama": "Puskesmas Denpasar Barat (Bali)", "alamat": "Jl. Gunung Agung No. 88", "petugas": "dr. Made (Dokter Jaga)"}
        }
    },
    "3": {
        "region": "Kalimantan, Sulawesi & Indonesia Timur",
        "units": {
            "31": {"nama": "Puskesmas Klandasan (Balikpapan)", "alamat": "Jl. Jend. Sudirman No. 2", "petugas": "dr. Farhan (Dokter Jaga)"},
            "32": {"nama": "Puskesmas Panakkukang (Makassar)", "alamat": "Jl. Pengayoman No. 18", "petugas": "Ns. Ayu (Perawat Jaga)"},
            "33": {"nama": "Puskesmas Abepura (Jayapura)", "alamat": "Jl. Raya Abepura No. 15", "petugas": "dr. Lukas (Dokter Jaga)"}
        }
    }
}

sessions = {}
chat_history = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hotline Tanggap Wabah Nasional</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #e9edef; margin: 0; padding: 20px; display: flex; gap: 20px; justify-content: center; flex-wrap: wrap; }
        .panel { background: #fff; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); display: flex; flex-direction: column; height: 85vh; overflow: hidden; }
        .phone-panel { width: 390px; border: 4px solid #1f2c34; }
        .agent-panel { width: 500px; border: 2px solid #005c4b; }
        .header { padding: 14px 16px; color: white; font-weight: bold; display: flex; justify-content: space-between; align-items: center; }
        .phone-header { background: #075e54; }
        .agent-header { background: #1e293b; }
        .sub-header { font-size: 12px; font-weight: normal; opacity: 0.9; }
        .chat-box { flex: 1; padding: 15px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; background: #efeae2; }
        .agent-chat-box { background: #f8fafc; }
        .msg { max-width: 80%; padding: 10px 14px; border-radius: 10px; font-size: 13.5px; line-height: 1.45; white-space: pre-line; }
        .msg-user { background: #d9fdd3; align-self: flex-end; border-bottom-right-radius: 2px; }
        .msg-bot { background: #ffffff; align-self: flex-start; border-bottom-left-radius: 2px; box-shadow: 0 1px 2px rgba(0,0,0,0.08); }
        .msg-human { background: #dbeafe; border-left: 4px solid #2563eb; align-self: flex-start; }
        .badge { display: inline-block; font-size: 10px; padding: 2px 6px; border-radius: 4px; margin-bottom: 4px; font-weight: bold; }
        .badge-bot { background: #e2e8f0; color: #475569; }
        .badge-human { background: #2563eb; color: white; }
        .input-area { display: flex; padding: 10px; background: #f0f2f5; gap: 8px; }
        input { flex: 1; padding: 10px 14px; border: 1px solid #ccc; border-radius: 20px; outline: none; font-size: 14px; }
        button { padding: 10px 18px; border: none; border-radius: 20px; cursor: pointer; font-weight: bold; color: white; }
        .btn-user { background: #00a884; }
        .btn-agent { background: #2563eb; }
        .btn-agent:disabled { background: #94a3b8; cursor: not-allowed; }
        .status-bar { padding: 8px 16px; background: #fef3c7; color: #92400e; font-size: 12px; font-weight: bold; text-align: center; }
        .status-active { background: #dcfce7; color: #166534; }
    </style>
</head>
<body>
    <div class="panel phone-panel">
        <div class="header phone-header">
            <div>
                🏥 Hotline Wabah Nasional
                <div class="sub-header">Akun Resmi Kemenkes & Puskesmas</div>
            </div>
            <button onclick="resetChat()" style="background:#128c7e; font-size:11px; padding:6px 10px;">Reset</button>
        </div>
        <div class="chat-box" id="userChat"></div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Ketik pesan / angka menu..." onkeypress="if(event.key==='Enter') sendUser()">
            <button class="btn-user" onclick="sendUser()">Kirim</button>
        </div>
    </div>

    <div class="panel agent-panel">
        <div class="header agent-header">
            <div>
                🩺 Dashboard Meja Jaga Puskesmas
                <div class="sub-header" id="unitTitle">Menunggu routing warga...</div>
            </div>
        </div>
        <div class="status-bar" id="agentStatus">MODE BOT MENU AKTIF (Petugas belum mengambil alih)</div>
        <div class="chat-box agent-chat-box" id="agentChat"></div>
        <div class="input-area">
            <input type="text" id="agentInput" placeholder="Tulis balasan langsung sebagai petugas medis..." disabled onkeypress="if(event.key==='Enter') sendAgent()">
            <button class="btn-agent" id="agentBtn" onclick="sendAgent()" disabled>Balas Manual</button>
        </div>
    </div>

<script>
    async function sendUser(customText = null) {
        const input = document.getElementById('userInput');
        const text = customText || input.value.trim();
        if (!text) return;
        input.value = '';

        const res = await fetch('/api/user_message', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message: text})
        });
        const data = await res.json();
        renderUI(data);
    }

    async function sendAgent() {
        const input = document.getElementById('agentInput');
        const text = input.value.trim();
        if (!text) return;
        input.value = '';

        const res = await fetch('/api/agent_reply', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message: text})
        });
        const data = await res.json();
        renderUI(data);
    }

    async function resetChat() {
        const res = await fetch('/api/reset', {method: 'POST'});
        const data = await res.json();
        renderUI(data);
    }

    function renderUI(data) {
        const userChat = document.getElementById('userChat');
        const agentChat = document.getElementById('agentChat');
        userChat.innerHTML = '';
        agentChat.innerHTML = '';

        data.history.forEach(item => {
            const uDiv = document.createElement('div');
            if (item.sender === 'user') {
                uDiv.className = 'msg msg-user';
                uDiv.textContent = item.text;
            } else if (item.sender === 'bot') {
                uDiv.className = 'msg msg-bot';
                uDiv.innerHTML = `<span class="badge badge-bot">Sistem Routing</span><br>${item.text}`;
            } else if (item.sender === 'human') {
                uDiv.className = 'msg msg-human';
                uDiv.innerHTML = `<span class="badge badge-human">${item.petugas}</span><br>${item.text}`;
            }
            userChat.appendChild(uDiv);

            const aDiv = uDiv.cloneNode(true);
            agentChat.appendChild(aDiv);
        });

        userChat.scrollTop = userChat.scrollHeight;
        agentChat.scrollTop = agentChat.scrollHeight;

        const statusEl = document.getElementById('agentStatus');
        const agentInput = document.getElementById('agentInput');
        const agentBtn = document.getElementById('agentBtn');
        const unitTitle = document.getElementById('unitTitle');

        if (data.human_mode) {
            statusEl.className = 'status-bar status-active';
            statusEl.textContent = '🟢 TERHUBUNG DENGAN PETUGAS MANUSIA - Silakan balas manual di bawah';
            agentInput.disabled = false;
            agentBtn.disabled = false;
            unitTitle.textContent = `${data.unit_name} (${data.petugas_name})`;
        } else {
            statusEl.className = 'status-bar';
            statusEl.textContent = '🟡 MODE BOT MENU AKTIF (Menunggu warga memilih Puskesmas & isi data)';
            agentInput.disabled = true;
            agentBtn.disabled = true;
            unitTitle.textContent = 'Menunggu routing warga...';
        }
    }

    window.onload = () => resetChat();
</script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/reset', methods=['POST'])
def reset():
    global sessions, chat_history
    sessions = {"step": "PILIH_LAYANAN"}
    chat_history = [{
        "sender": "bot",
        "text": "🏥 HOTLINE NASIONAL TANGGAP WABAH\nTetap tenang, kami siap memandu Anda ke Puskesmas terdekat.\n\nBalas dengan angka layanan:\n1. Konsultasi Gejala & Triase Awal\n2. Info Lokasi Isolasi / Vaksinasi\n3. Lapor Dugaan Kasus di Lingkungan\n4. Cek Fakta & Edukasi Wabah"
    }]
    return jsonify({"history": chat_history, "human_mode": False})

@app.route('/api/user_message', methods=['POST'])
def user_message():
    msg = request.json.get("message", "").strip()
    chat_history.append({"sender": "user", "text": msg})
    step = sessions.get("step", "PILIH_LAYANAN")

    if msg == "0":
        return reset()

    if step == "PILIH_LAYANAN":
        layanan_map = {"1": "Konsultasi Gejala", "2": "Info Vaksin/Isolasi", "3": "Lapor Kasus", "4": "Edukasi Wabah"}
        if msg not in layanan_map:
            chat_history.append({"sender": "bot", "text": "Pilihan tidak valid. Ketik angka 1 sampai 4."})
        else:
            sessions["layanan"] = layanan_map[msg]
            sessions["step"] = "PILIH_REGIONAL"
            chat_history.append({
                "sender": "bot",
                "text": f"Layanan: {sessions['layanan']}.\n\nPilih Regional wilayah Anda:\n1. Sumatera\n2. Jawa & Bali\n3. Kalimantan, Sulawesi & Timur\n\n(Ketik 0 untuk ulang)"
            })

    elif step == "PILIH_REGIONAL":
        if msg not in DATABASE_PUSKESMAS:
            chat_history.append({"sender": "bot", "text": "Regional tidak valid. Ketik angka 1, 2, atau 3."})
        else:
            sessions["regional"] = msg
            sessions["step"] = "PILIH_PUSKESMAS"
            reg = DATABASE_PUSKESMAS[msg]
            teks = f"Titik Layanan Puskesmas di {reg['region']}:\n"
            for kode, info in reg["units"].items():
                teks += f"{kode}. {info['nama']}\n"
            teks += "\nBalas dengan kode angka Puskesmas tujuan Anda:"
            chat_history.append({"sender": "bot", "text": teks})

    elif step == "PILIH_PUSKESMAS":
        reg = DATABASE_PUSKESMAS.get(sessions.get("regional"), {})
        unit = reg.get("units", {}).get(msg)
        if not unit:
            chat_history.append({"sender": "bot", "text": "Kode Puskesmas tidak ditemukan. Masukkan kode yang tertera."})
        else:
            sessions["unit"] = unit
            sessions["step"] = "ISI_BIODATA"
            chat_history.append({
                "sender": "bot",
                "text": f"Anda akan terhubung ke:\n📍 {unit['nama']}\n({unit['alamat']})\n\nSilakan ketik Nama, Usia, Alamat Domisili, dan Keluhan Anda dalam satu pesan:"
            })

    elif step == "ISI_BIODATA":
        sessions["step"] = "HUMAN_MODE"
        unit = sessions["unit"]
        chat_history.append({
            "sender": "bot",
            "text": f"✅ Data diteruskan ke Meja Jaga {unit['nama']}.\n\nAnda kini terhubung langsung dengan {unit['petugas']}. Sistem otomatis dimatikan—petugas kami akan membalas langsung secara manual."
        })

    elif step == "HUMAN_MODE":
        pass

    is_human = (sessions.get("step") == "HUMAN_MODE")
    unit = sessions.get("unit", {})
    return jsonify({
        "history": chat_history,
        "human_mode": is_human,
        "unit_name": unit.get("nama", ""),
        "petugas_name": unit.get("petugas", "")
    })

@app.route('/api/agent_reply', methods=['POST'])
def agent_reply():
    msg = request.json.get("message", "").strip()
    unit = sessions.get("unit", {})
    chat_history.append({
        "sender": "human",
        "petugas": unit.get("petugas", "Petugas Puskesmas"),
        "text": msg
    })
    return jsonify({
        "history": chat_history,
        "human_mode": True,
        "unit_name": unit.get("nama", ""),
        "petugas_name": unit.get("petugas", "")
    })

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)