import cv2
import serial
import time

esp32 = serial.Serial("/dev/ttyUSB0", 9600, timeout=1)
time.sleep(2)

cap = cv2.VideoCapture(0)
frame = None

def click_mouse(event, x, y, flags, param):
    global frame

    if event == cv2.EVENT_LBUTTONDOWN and frame is not None:
        h, w = frame.shape[:2]

        if x < w // 2:
            print("IZQUIERDA -> ADELANTE")
            esp32.write("F\n".encode())
        else:
            print("DERECHA -> ATRAS")
            esp32.write("B\n".encode())

cv2.namedWindow("Camara")
cv2.setMouseCallback("Camara", click_mouse)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h, w = frame.shape[:2]
    cv2.line(frame, (w//2, 0), (w//2, h), (255,255,255), 2)

    cv2.imshow("Camara", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
esp32.close()