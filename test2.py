import cv2

url = "http://10.73.118.5:81/stream"

cap = cv2.VideoCapture(url)

print("Opened:", cap.isOpened())

ret, frame = cap.read()

print("Ret:", ret)

if ret:
    cv2.imshow("ESP32", frame)
    cv2.waitKey(0)