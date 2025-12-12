#!/bin/bash
# Script untuk setup automatis sistem deteksi kantuk

echo "================================================"
echo "  Setup Sistem Deteksi Kantuk"
echo "================================================"
echo ""

# Cek apakah python3 terinstall
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 tidak ditemukan. Silakan install Python terlebih dahulu."
    exit 1
fi

# Buat virtual environment jika belum ada
if [ ! -d "venv" ]; then
    echo "[1/4] Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Gagal membuat virtual environment."
        exit 1
    fi
    echo "[INFO] Virtual environment berhasil dibuat."
else
    echo "[INFO] Virtual environment sudah ada."
fi

echo ""
echo "[2/4] Activating virtual environment..."
source venv/bin/activate

echo ""
echo "[3/4] Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "[ERROR] Gagal menginstall dependencies."
    deactivate
    exit 1
fi

echo ""
echo "[4/4] Downloading facial landmarks model..."

# Cek apakah model sudah ada
if [ -f "shape_predictor_68_face_landmarks.dat" ]; then
    echo "[INFO] Model sudah terdownload."
else
    # Download model
    if command -v wget &> /dev/null; then
        wget http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
    elif command -v curl &> /dev/null; then
        curl -O http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
    else
        echo "[ERROR] wget atau curl tidak ditemukan. Silakan download model secara manual."
        echo "       URL: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
        exit 1
    fi
    
    echo ""
    echo "[INFO] Extracting model..."
    
    # Extract file
    if command -v bunzip2 &> /dev/null; then
        bunzip2 shape_predictor_68_face_landmarks.dat.bz2
    else
        echo "[ERROR] bunzip2 tidak ditemukan. Silakan ekstrak file .bz2 secara manual."
        exit 1
    fi
fi

deactivate

echo ""
echo "================================================"
echo "  Setup selesai!"
echo "================================================"
echo ""
echo "Untuk menjalankan program:"
echo "  1. Aktifkan virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Jalankan program:"
echo "     python drowsiness_detector.py"
echo ""
echo "  3. Tekan 'q' untuk keluar dari program"
echo ""
echo "  4. Deaktivasi venv setelah selesai:"
echo "     deactivate"
echo ""
