import cv2
import datetime
import time

# IP-kameran stream
stream_url = ""  # laita kameran ip ja käyttäjä,salana tähän

cap = cv2.VideoCapture(stream_url)

# Tarkista että yhteys toimii
if not cap.isOpened():
    print("Virhe: Ei saada yhteyttä kameraan!")
    exit()

print("Yhteys kameraan muodostettu. Odotetaan liikettä...")

ret, frame1 = cap.read()
ret, frame2 = cap.read()

# Viiveen lisäys kuvien välillä (estää turhan herkän reagoinnin)
cooldown = 0
cooldown_time = 5  # sekuntia ennen seuraavaa tallennusta

while cap.isOpened():
    diff = cv2.absdiff(frame1, frame2)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 20, 255, cv2.THRESH_BINARY)
    dilated = cv2.dilate(thresh, None, iterations=3)
    contours, _ = cv2.findContours(dilated, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    current_time = time.time()
    
    # Jos löytyy isoja liikkeitä ja cooldown on ohi
    if current_time > cooldown:
        for contour in contours:
            if cv2.contourArea(contour) > 300:  # säädä herkkyyttä
                timestamp = datetime.datetime.now()
                print(f"Liike havaittu! {timestamp}")

                # Tallennetaan kuva
                filename = f"kuva_{timestamp.strftime('%Y%m%d_%H%M%S')}.jpg"
                cv2.imwrite(filename, frame1)
                print(f"Kuva tallennettu: {filename}")
                
                # Aseta cooldown
                cooldown = current_time + cooldown_time
                break

    frame1 = frame2
    ret, frame2 = cap.read()
    
    if not ret:
        print("Virhe: Kuvan lukeminen epäonnistui. Yritetään uudelleen...")
        time.sleep(1)
        cap.release()
        cap = cv2.VideoCapture(stream_url)
        ret, frame1 = cap.read()
        ret, frame2 = cap.read()
        continue
    
    # Pieni viive välttämään CPU:n ylikuormituksen
    time.sleep(0.1)

cap.release()
cv2.destroyAllWindows()