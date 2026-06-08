import cv2
import numpy as np
import time
import threading
import requests

# ============================
# IPs
# ============================

# ESP32-CAM
CAM_URL = "http://192.168.100.106/stream"

# ESP32 normal puente hacia Arduino
ESP32_MOTOR = "http://192.168.100.107"

# ============================
# Cámara
# ============================

cap = cv2.VideoCapture(CAM_URL)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

frame_actual = None
running = True

# ============================
# Estados para no saturar comandos
# ============================

ultimo_cmd = ""
ultimo_v = -1
ultimo_d = -1
ultimo_rojo = time.time()

def send(cmd):
    global ultimo_cmd

    if ultimo_cmd != cmd:
        try:
            requests.get(f"{ESP32_MOTOR}/{cmd}", timeout=0.2)
            print("CMD:", cmd)
            ultimo_cmd = cmd
        except:
            print("No se pudo enviar:", cmd)

def send_val(prefix, value):
    global ultimo_v, ultimo_d

    value = int(value)

    try:
        if prefix == "V":
            if abs(value - ultimo_v) >= 10:
                requests.get(f"{ESP32_MOTOR}/V?valor={value}", timeout=0.2)
                print("V" + str(value))
                ultimo_v = value

        elif prefix == "D":
            if abs(value - ultimo_d) >= 10:
                requests.get(f"{ESP32_MOTOR}/D?valor={value}", timeout=0.2)
                print("D" + str(value))
                ultimo_d = value

    except:
        print("No se pudo enviar valor:", prefix, value)

def leer_camara():
    global frame_actual, running

    while running:
        ret, frame = cap.read()
        if ret:
            frame_actual = frame

threading.Thread(target=leer_camara, daemon=True).start()

# STOP al inicio por seguridad
send("S")
time.sleep(1)

while True:
    if frame_actual is None:
        send("S")
        print("Esperando imagen...")
        time.sleep(0.1)
        continue

    frame = cv2.resize(frame_actual.copy(), (320, 240))
    h, w = frame.shape[:2]

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Rojo en HSV
    mask1 = cv2.inRange(hsv, np.array([0, 120, 70]), np.array([10, 255, 255]))
    mask2 = cv2.inRange(hsv, np.array([170, 120, 70]), np.array([180, 255, 255]))
    mask = mask1 + mask2

    mask = cv2.erode(mask, None, iterations=1)
    mask = cv2.dilate(mask, None, iterations=1)

    contornos, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    rojo_detectado = False

    if contornos:
        contorno = max(contornos, key=cv2.contourArea)
        area = cv2.contourArea(contorno)

        if area > 500:
            rojo_detectado = True
            ultimo_rojo = time.time()

            x, y, wb, hb = cv2.boundingRect(contorno)
            cx = x + wb // 2
            cy = y + hb // 2

            cv2.rectangle(frame, (x, y), (x + wb, y + hb), (0, 255, 0), 2)
            cv2.circle(frame, (cx, cy), 5, (255, 0, 0), -1)

            centro = w // 2
            error = cx - centro
            zona_muerta = 35

            cv2.line(frame, (centro, 0), (centro, h), (255, 255, 255), 1)

            # Fuerza de dirección según error
            fuerza_dir = min(255, max(130, abs(error) * 2))
            send_val("D", fuerza_dir)

            if error < -zona_muerta:
                send("L")
            elif error > zona_muerta:
                send("R")
            else:
                send("C")

            # Velocidad según distancia aproximada
            if area > 9000:
                velocidad = 90
            elif area > 5000:
                velocidad = 120
            elif area > 2500:
                velocidad = 150
            else:
                velocidad = 180

            send_val("V", velocidad)
            send("A")

            cv2.putText(frame, f"ROJO Area:{int(area)} Vel:{velocidad}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                        0.6, (255, 255, 255), 2)

    if not rojo_detectado:
        send("S")

    # Failsafe extra
    if time.time() - ultimo_rojo > 0.3:
        send("S")

    cv2.imshow("Camara ESP32-CAM", frame)
    cv2.imshow("Mascara Roja", mask)

    tecla = cv2.waitKey(1) & 0xFF

    if tecla == ord("s"):
        send("S")

    if tecla == ord("q"):
        send("S")
        break

running = False
send("S")
cap.release()
cv2.destroyAllWindows()