import cv2
import dlib
import numpy as np
from scipy.spatial import distance
from imutils import face_utils
import time
import pygame
from threading import Thread


def list_available_cameras(max_cameras=10):
    """
    Mendeteksi semua camera yang tersedia di sistem
    
    Args:
        max_cameras: Maximum number of camera indices to check
        
    Returns:
        list: List of available camera indices
    """
    available_cameras = []
    
    print("[INFO] Mencari camera yang tersedia...")
    
    for i in range(max_cameras):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                available_cameras.append(i)
                # Get camera info
                width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
                height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
                print(f"  ✓ Camera {i}: {int(width)}x{int(height)}")
            cap.release()
    
    if not available_cameras:
        print("  ✗ Tidak ada camera yang terdeteksi!")
    
    return available_cameras


def select_camera_interactive():
    """
    Mode interaktif untuk memilih camera
    
    Returns:
        int: Index camera yang dipilih user, atau None jika tidak ada
    """
    available = list_available_cameras()
    
    if not available:
        print("\n[ERROR] Tidak ada camera yang tersedia!")
        return None
    
    print(f"\n{'='*50}")
    print("CAMERA YANG TERSEDIA:")
    print(f"{'='*50}")
    
    for idx in available:
        print(f"  [{idx}] Camera {idx}")
    
    print(f"{'='*50}")
    
    # Jika hanya ada 1 camera, gunakan langsung
    if len(available) == 1:
        camera_index = available[0]
        print(f"\n[INFO] Hanya 1 camera tersedia, otomatis menggunakan camera {camera_index}")
        return camera_index
    
    # Minta user input
    while True:
        try:
            user_input = input(f"\nPilih camera index {available} (default: {available[0]}): ").strip()
            
            # Jika user tekan Enter, gunakan default
            if user_input == "":
                camera_index = available[0]
                print(f"[INFO] Menggunakan camera {camera_index} (default)")
                return camera_index
            
            # Parse user input
            camera_index = int(user_input)
            
            # Validasi apakah camera tersedia
            if camera_index in available:
                print(f"[INFO] Camera {camera_index} dipilih!")
                return camera_index
            else:
                print(f"[ERROR] Camera {camera_index} tidak tersedia! Pilih dari: {available}")
        
        except ValueError:
            print("[ERROR] Input tidak valid! Masukkan angka.")
        except KeyboardInterrupt:
            print("\n[INFO] Dibatalkan oleh user")
            return None


class DrowsinessDetector:
    """Class untuk mendeteksi kantuk menggunakan facial landmarks"""
    
    EYE_AR_THRESH = 0.25  # Threshold EAR
    EYE_AR_CONSEC_FRAMES = 20
    
    def __init__(self, predictor_path="shape_predictor_68_face_landmarks.dat"):
        """
        Inisialisasi detector
        
        Args:
            predictor_path: Path ke file model dlib predictor
        """
        print("[INFO] Memuat facial landmark predictor...")
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor(predictor_path)
        
        print("[INFO] Menginisialisasi audio system...")
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.alarm_playing = False
        
        # Index untuk mata kiri dan kanan di dataset
        # Mata kiri: 42-47, Mata kanan: 36-41
        (self.lStart, self.lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
        (self.rStart, self.rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]

        self.alarm_on = False
        self.total_drowsy = 0
        
    def sound_alarm(self):
        if not self.alarm_playing:
            self.alarm_playing = True
            sample_rate = 22050
            duration = 0.3
            frequency = 1000
            
            n_samples = int(round(duration * sample_rate))
            buf = np.zeros((n_samples, 2), dtype=np.int16)
            max_sample = 2**(16 - 1) - 1
            
            for i in range(n_samples):
                t = float(i) / sample_rate
                buf[i][0] = int(round(max_sample * 0.3 * np.sin(2 * np.pi * frequency * t)))
                buf[i][1] = buf[i][0]
            
            sound = pygame.sndarray.make_sound(buf)
            
            for _ in range(3):
                sound.play()
                time.sleep(0.2)
            
            self.alarm_playing = False
    
    def eye_aspect_ratio(self, eye):
        """
        Menghitung Eye Aspect Ratio (EAR)
        
        EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
        
        Args:
            eye: Array koordinat 6 titik landmark mata
            
        Returns:
            float: Nilai EAR
        """
        A = distance.euclidean(eye[1], eye[5])
        B = distance.euclidean(eye[2], eye[4])
        
        C = distance.euclidean(eye[0], eye[3])
        
        ear = (A + B) / (2.0 * C)
        return ear
    
    def detect_drowsiness(self, camera_index=0):
        """
        Main function untuk menjalankan deteksi kantuk real-time
        
        Args:
            camera_index: Index kamera yang akan digunakan (default: 0)
        """
        print(f"[INFO] Memulai video stream dari camera {camera_index}...")
        print("[INFO] Tekan 'q' untuk keluar")
        
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            print("[ERROR] Tidak dapat mengakses webcam!")
            return
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        time.sleep(1.0)
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("[ERROR] Gagal membaca frame")
                break
            
            frame = cv2.resize(frame, (640, 480))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            faces = self.detector(gray, 0)
            
            for face in faces:
                shape = self.predictor(gray, face)
                shape = face_utils.shape_to_np(shape)
                
                leftEye = shape[self.lStart:self.lEnd]
                rightEye = shape[self.rStart:self.rEnd]
                
                leftEAR = self.eye_aspect_ratio(leftEye)
                rightEAR = self.eye_aspect_ratio(rightEye)
                
                ear = (leftEAR + rightEAR) / 2.0
                
                leftEyeHull = cv2.convexHull(leftEye)
                rightEyeHull = cv2.convexHull(rightEye)
                cv2.drawContours(frame, [leftEyeHull], -1, (0, 255, 0), 1)
                cv2.drawContours(frame, [rightEyeHull], -1, (0, 255, 0), 1)
                
                if ear < self.EYE_AR_THRESH:
                    self.counter += 1
                    
                    if self.counter >= self.EYE_AR_CONSEC_FRAMES:
                        if not self.alarm_on:
                            self.alarm_on = True
                            self.total_drowsy += 1
                            Thread(target=self.sound_alarm, daemon=True).start()
                        
                        cv2.putText(frame, "TURU ALERT!", (10, 30),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        
                        cv2.rectangle(frame, 
                                    (face.left(), face.top()),
                                    (face.right(), face.bottom()),
                                    (0, 0, 255), 2)
                else:
                    self.counter = 0
                    self.alarm_on = False
                    
                    cv2.rectangle(frame, 
                                (face.left(), face.top()),
                                (face.right(), face.bottom()),
                                (0, 255, 0), 2)
                
                cv2.putText(frame, f"EAR: {ear:.2f}", (300, 30),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                cv2.putText(frame, f"Total Drowsy: {self.total_drowsy}", (10, 90),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            if len(faces) == 0:
                cv2.putText(frame, "No Face Detected", (10, 30),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            cv2.imshow("Drowsiness Detection", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                print("[INFO] Keluar dari program...")
                break
        
        print(f"[INFO] Total drowsy events: {self.total_drowsy}")
        cap.release()
        cv2.destroyAllWindows()


def main():
    """Main function"""
    print("=" * 60)
    print(" " * 15 + "DROWSINESS DETECTION SYSTEM")
    print("=" * 60)
    
    try:
        # Mode interaktif: pilih camera dari list
        camera_index = select_camera_interactive()
        
        if camera_index is None:
            print("\n[INFO] Program dibatalkan")
            return
        
        print(f"\n{'='*60}")
        print(f"  STARTING DROWSINESS DETECTION")
        print(f"  Camera Index: {camera_index}")
        print(f"  Tekan 'q' untuk keluar")
        print(f"{'='*60}\n")
        
        # Inisialisasi detector
        detector = DrowsinessDetector()
        
        # Jalankan detection
        detector.detect_drowsiness(camera_index=camera_index)
        
    except FileNotFoundError:
        print("\n[ERROR] File 'shape_predictor_68_face_landmarks.dat' tidak ditemukan!")
        print("[INFO] Download dari: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
        print("[INFO] Ekstrak file .bz2 dan letakkan di direktori yang sama dengan script ini")
    except Exception as e:
        print(f"\n[ERROR] Terjadi kesalahan: {str(e)}")


if __name__ == "__main__":
    main()
