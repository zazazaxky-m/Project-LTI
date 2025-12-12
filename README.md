# Sistem Deteksi Kantuk (Drowsiness Detection)

Sistem deteksi kantuk real-time menggunakan OpenCV dan dlib yang dapat mendeteksi apakah seseorang mengantuk berdasarkan Eye Aspect Ratio (EAR) dengan audio alert.

## 📋 Deskripsi

Sistem ini bekerja dengan:
1. Mendeteksi wajah menggunakan dlib face detector
2. Mengidentifikasi 68 facial landmarks
3. Menghitung Eye Aspect Ratio (EAR) dari koordinat mata
4. Memberikan alert visual dan audio ketika mata tertutup untuk durasi tertentu

## 🎯 Fitur

- ✅ **Mode interaktif** untuk memilih camera (DroidCam/USB Camera support)
- ✅ Deteksi wajah real-time melalui webcam
- ✅ Perhitungan Eye Aspect Ratio (EAR)
- ✅ **Audio alert** (beep sound) ketika terdeteksi kantuk
- ✅ Alert visual dengan kotak merah di wajah
- ✅ Tracking jumlah kejadian mengantuk
- ✅ Visualisasi mata dengan outline hijau
- ✅ Status EAR ditampilkan di layar

## 🔧 Instalasi

> [!IMPORTANT]
> **Python 3.7+**: Sistem ini memerlukan virtual environment. Ikuti langkah Quick Start di bawah.

### Quick Start (Recommended)

```bash
cd Project-LTI

# Setup otomatis (membuat venv, install dependencies, download model)
bash setup.sh

# Aktifkan virtual environment
source venv/bin/activate

# Jalankan program
python drowsiness_detector.py
```

### Manual Setup

#### 1. Buat Virtual Environment

```bash
# Buat virtual environment
python3 -m venv venv

# Aktifkan venv
source venv/bin/activate  # Linux/Mac
# atau
venv\Scripts\activate     # Windows
```

#### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `opencv-python` - Untuk video capture dan processing
- `dlib` - Untuk face detection dan facial landmarks
- `numpy` - Untuk komputasi numerik
- `scipy` - Untuk perhitungan jarak Euclidean
- `imutils` - Utilities untuk face landmarks
- `pygame` - Untuk audio alert system

**Catatan untuk dlib:**
- Pada Linux: Mungkin memerlukan cmake dan kompiler C++
  ```bash
  sudo apt-get install cmake build-essential
  ```
- Pada Windows: Gunakan pre-built wheel atau install Visual Studio Build Tools

#### 3. Download Pre-trained Model

Download model facial landmarks dari dlib:

```bash
# Download file (99MB)
wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2

# Ekstrak file
bunzip2 shape_predictor_68_face_landmarks.dat.bz2
```

Atau download manual dari [link ini](http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2) dan ekstrak ke direktori project.

## 🚀 Cara Penggunaan

### Jalankan Program

```bash
# Pastikan venv sudah aktif
source venv/bin/activate

# Jalankan program
python drowsiness_detector.py
```

### Mode Interaktif

Program akan otomatis:
1. **Scan semua camera** yang tersedia (webcam, DroidCam, USB camera, dll)
2. **Tampilkan list camera** dengan index dan resolusi
3. **Minta user memilih** camera yang akan digunakan

**Contoh output:**
```
============================================================
               DROWSINESS DETECTION SYSTEM
============================================================
[INFO] Mencari camera yang tersedia...
  ✓ Camera 0: 640x480
  ✓ Camera 2: 1920x1080

==================================================
CAMERA YANG TERSEDIA:
==================================================
  [0] Camera 0
  [2] Camera 2
==================================================

Pilih camera index [0, 2] (default: 0): 2
```

> [!TIP]
> **DroidCam Support**: Jika Anda menggunakan DroidCam atau virtual camera lainnya, camera tersebut akan otomatis terdeteksi dan muncul di list. Tinggal pilih index yang sesuai!

### Kontrol

- Posisikan wajah Anda di depan kamera
- Program akan otomatis mendeteksi kantuk
- Tekan **'q'** untuk keluar

### Indikator

- **Kotak hijau** di wajah = Mata terbuka, tidak mengantuk ✅
- **Kotak merah** + teks "DROWSINESS ALERT!" = Terdeteksi mengantuk 🚨
- **Audio beep** 3x saat alarm (1000 Hz, 0.3 detik per beep) 🔊
- **EAR value** ditampilkan di pojok kanan atas
- **Total Drowsy** menunjukkan total kejadian mengantuk

## ⚙️ Kustomisasi Parameter

Edit file `drowsiness_detector.py` untuk menyesuaikan sensitivitas:

```python
class DrowsinessDetector:
    # Threshold EAR (semakin rendah = lebih sensitif)
    EYE_AR_THRESH = 0.20  # Default: 0.20
    
    # Jumlah frame konsekutif sebelum alert
    # Pada 30 fps, 20 frames ≈ 0.67 detik
    EYE_AR_CONSEC_FRAMES = 20  # Default: 20
```

### Rekomendasi Setting

| Use Case | EYE_AR_THRESH | EYE_AR_CONSEC_FRAMES | Keterangan |
|----------|---------------|----------------------|------------|
| **Lebih sensitif** | `0.25` | `15` | Alarm lebih cepat |
| **Default** | `0.20` | `20` | Balanced |
| **Kurang sensitif** | `0.18` | `30` | Untuk mata kecil |

### Audio Alert Settings

Edit di method `sound_alarm()`:

```python
def sound_alarm(self):
    # Kustomisasi audio
    frequency = 1000      # Frekuensi beep dalam Hz (default: 1000)
    duration = 0.3        # Durasi per beep dalam detik (default: 0.3)
    
    for _ in range(3):    # Jumlah beep (default: 3)
        sound.play()
        time.sleep(0.2)   # Jeda antar beep (default: 0.2)
```

## 📊 Cara Kerja Eye Aspect Ratio (EAR)

EAR dihitung dengan formula:

```
       ||p2-p6|| + ||p3-p5||
EAR = ─────────────────────────
           2 * ||p1-p4||
```

**Ilustrasi 6 titik landmark mata:**
```
    p2  p3
   ●────●
  ●      ● 
 p1      p4
  ●      ●
   ●────●
    p5  p6
```

**Prinsip:**
- `p1-p4`: Jarak horizontal mata (pembagi)
- `p2-p6, p3-p5`: Jarak vertikal mata (pembilang)
- **Mata terbuka**: EAR ≈ 0.25-0.35
- **Mata tertutup**: EAR ≈ 0.1-0.2

**Deteksi Kantuk:**
1. Jika EAR < threshold (0.20) selama 20 frame berturut-turut
2. System akan trigger alarm visual + audio
3. Counter direset saat mata terbuka kembali

## 🔍 Troubleshooting

### Camera tidak terdeteksi

**Jika tidak ada camera yang muncul:**
1. Pastikan camera/webcam terpasang dengan benar
2. Untuk DroidCam: pastikan DroidCam client sudah running
3. Test camera dengan aplikasi lain (Cheese, GUVCView, dll)

### Model file tidak ditemukan

```
[ERROR] File 'shape_predictor_68_face_landmarks.dat' tidak ditemukan!
```

**Solusi:**
```bash
# Jalankan setup.sh untuk auto-download
bash setup.sh

# Atau manual:
wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
bunzip2 shape_predictor_68_face_landmarks.dat.bz2
```

### Wajah tidak terdeteksi

- ✅ Pastikan pencahayaan cukup
- ✅ Posisikan wajah menghadap langsung ke kamera
- ✅ Jangan terlalu dekat atau jauh (jarak ideal: 50cm-1m)
- ✅ Hindari backlight yang terlalu kuat

### Dependencies error saat install dlib

**Pada Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
pip install dlib
```

**Pada Windows:**
Download pre-built wheel dari [GitHub releases](https://github.com/jloh02/dlib/releases)

## 🎥 Menggunakan Virtual Camera (DroidCam)

### Setup DroidCam

1. **Install DroidCam di smartphone dan PC**
   - Android: [Google Play Store](https://play.google.com/store/apps/details?id=com.dev47apps.droidcam)
   - PC: [DroidCam Client](https://www.dev47apps.com/droidcam/linux/)

2. **Connect smartphone ke PC**
   - Via USB atau WiFi
   - Jalankan DroidCam di kedua device

3. **Jalankan program drowsiness detector**
   ```bash
   python drowsiness_detector.py
   ```

4. **Pilih DroidCam dari list**
   - DroidCam biasanya muncul sebagai camera index 1 atau 2
   - Pilih sesuai dengan yang muncul di list

## 📊 Technical Details

### Performance

- **Frame rate**: ~30 FPS (tergantung hardware)
- **Detection latency**: < 100ms
- **Alarm trigger time**: ~0.67 detik (20 frames @ 30fps)

### Camera Support

- ✅ Built-in webcam
- ✅ USB external camera
- ✅ DroidCam (virtual camera)
- ✅ OBS Virtual Camera
- ✅ v4l2loopback (Linux)

## 📦 Requirements

- Python 3.7+
- OpenCV (opencv-python) >= 4.8.0
- dlib >= 19.24.0
- NumPy >= 1.24.0
- SciPy >= 1.10.0
- imutils >= 0.5.4
- pygame >= 2.5.0
- Webcam atau virtual camera

## 🔬 Algorithm Reference

**Eye Aspect Ratio (EAR)**:
- Paper: Soukupová and Čech (2016) - "Real-Time Eye Blink Detection using Facial Landmarks"
- Facial landmarks: dlib's 68-point model

---

**Selamat mencoba! Jangan mengantuk saat berkendara! 😴🚗**

