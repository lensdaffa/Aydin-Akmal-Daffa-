from flask import Flask, jsonify, request, render_template
import requests

# --- Konfigurasi API ---
API_KEY = "e0001319717fe0b29394afef6bbd479e" # Key aman di server
app = Flask(__name__)

# --- Fungsi API (Sama seperti sebelumnya) ---

def get_coordinates(city_name):
    geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit=1&appid={API_KEY}"
    try:
        response = requests.get(geo_url)
        response.raise_for_status()
        data = response.json()
        if data:
            return data[0]['lat'], data[0]['lon']
        return None, None
    except requests.exceptions.RequestException:
        return None, None

def get_air_quality(lat, lon):
    air_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
    try:
        response = requests.get(air_url)
        response.raise_for_status()
        data = response.json()
        if data and 'list' in data and data['list']:
            aqi = data['list'][0]['main']['aqi']
            components = data['list'][0]['components']
            return aqi, components
        return None, None
    except requests.exceptions.RequestException:
        return None, None

def aqi_description(aqi):
    descriptions = {
        1: "Baik 😊",
        2: "Sedang 🙂",
        3: "Tidak sehat untuk kelompok sensitif 😐",
        4: "Tidak sehat 😷",
        5: "Sangat tidak sehat 😱"
    }
    return descriptions.get(aqi, "Tidak diketahui")

# --- Flask Route untuk Tampilan Halaman Utama ---
@app.route('/')
def index():
    # Hanya me-render template HTML. Semua data ditangani JS.
    return render_template('index.html')

# --- Flask API Endpoint yang Dipanggil oleh JavaScript ---
@app.route('/api/air-quality', methods=['GET'])
def api_air_quality():
    city_name = request.args.get('city')
    
    if not city_name:
        return jsonify({"error": "Nama kota diperlukan"}), 400

    # 1. Ambil Koordinat
    lat, lon = get_coordinates(city_name)
    if lat is None or lon is None:
        return jsonify({"error": f"Kota '{city_name.title()}' tidak ditemukan."}), 404

    # 2. Ambil Kualitas Udara
    aqi, components = get_air_quality(lat, lon)
    
    if aqi:
        # 3. Kirim Hasil ke Frontend
        result = {
            "city": city_name.title(),
            "aqi": aqi,
            "description": aqi_description(aqi),
            "components": components
        }
        return jsonify(result), 200
    else:
        return jsonify({"error": "Gagal mengambil data kualitas udara."}), 500

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0')
    