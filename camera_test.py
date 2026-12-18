from picamera2 import Picamera2
import cv2

# ---------------- Réglages caméra ----------------
desired_width = 640
desired_height = 480
save_path = "test_camera.avi"  # Chemin de sauvegarde de la vidéo (.avi)

picam2 = Picamera2()
picam2.preview_configuration.main.size = (desired_width, desired_height)
picam2.preview_configuration.main.format = "RGB888"
picam2.preview_configuration.align()
picam2.configure("preview")
picam2.start()

fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter(save_path, fourcc, 30, (desired_width, desired_height))

try:
    while True:
        image = picam2.capture_array()
        if image is None:
            continue

        # Retourner l'image si la caméra est montée à l'envers
        image = cv2.flip(image, 0)
        image = cv2.flip(image, 1)

        cv2.putText(image, "Test camera - 'q' pour quitter", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (45, 25, 2), 2)
        cv2.imshow("Camera Test", image)
        out.write(image)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
except KeyboardInterrupt:
    pass
finally:
    out.release()
    picam2.stop()
    cv2.destroyAllWindows()
