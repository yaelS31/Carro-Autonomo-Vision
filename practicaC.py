import cv2
import serial
import time

# Abrir puerto serial
esp32 = serial.Serial("/dev/ttyUSB0", 9600, timeout=1)
time.sleep(2)

cap = cv2.VideoCapture(0)
frame = None

def click_mouse(event, x, y, flags, param):
    global frame

    if event == cv2.EVENT_LBUTTONDOWN and frame is not None:
        b, g, r = frame[y, x]  # OpenCV usa BGR

        r = int(r)
        g = int(g)
        b = int(b)

        print(f"RGB seleccionado: {r}, {g}, {b}")

        # Enviar datos al ESP32
        esp32.write(f"{r},{g},{b}\n".encode())

cv2.namedWindow("Camara")
cv2.setMouseCallback("Camara", click_mouse)

while True:
    ret, frame = cap.read()
    if not ret:
        print("No se pudo leer la camara")
        break

    cv2.imshow("Camara", frame)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
esp32.close()