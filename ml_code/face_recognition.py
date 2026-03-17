# % -*- coding: utf-8 -*-

import cv2
import pickle
#from hostel.models import *
import datetime
import os
#print(os.listdir('ml_code/database'))
label=list(os.listdir('ml_code/database'))



 

def face_recognize(status):
    base_dir="ml_code/"
    label=list(os.listdir('ml_code/database'))
    
    # create objects
    cam = cv2.VideoCapture(0)
    #model = cv2.createFisherFaceRecognizer()
    #model = cv2.face.FisherFaceRecognizer_create()
    model = cv2.face.LBPHFaceRecognizer_create()
    faceD = cv2.CascadeClassifier(base_dir+"haarcascade_frontalface_default.xml")

    try:
        f= open(base_dir+"cand.txt","w")
        f.write("")
        f.close()
    except:
        pass
        
    i=0
    flag=0
    uid = None

    try:
        f=open(base_dir+"candt.txt", "r")
        contents =f.read()
        print(contents)
    except:
        pass


    try:
        with open(base_dir+'model.pkl', 'rb') as f:
                ids = pickle.load(f)
        model.read(base_dir+'model.xml')
    except Exception as e:
        print(f"Model loading error: {e}")
        cam.release()
        return None

    while (cam.isOpened()):
        ret, frame = cam.read()
        if not(ret):
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = faceD.detectMultiScale(gray, 1.3, 5)
        for (x,y,w,h) in faces:
            cv2.rectangle(frame,(x,y),(x+w,y+h),(255,0,0),2)
            face = gray[y:y+h,x:x+w]
            face = cv2.resize(face,(130,100))
            
            try:
                result = model.predict(face)
                print(label)
                print(result)
                
                # Check bounds
                idx = int(result[0])
                if 0 <= idx < len(label):
                    print("prediction:",label[idx])
                    uid=label[idx]
                    
                    time= datetime.datetime.now()
                    print(uid)
                    print(time)
                    print(status)
                    if result[1]<75: # Strict threshold, maybe lower is stricter? Usually lower dist = better match for LBPH
                         flag=1
                else:
                    print(f"Index {idx} out of bounds for labels {label}")
            except Exception as e:
                print(f"Prediction error: {e}")
                
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                 
               
        cv2.imshow("Face Recognition Login", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            cam.release()
            cv2.destroyAllWindows()
            break
            
        if flag==1:
            cam.release()
            cv2.destroyAllWindows()
            #user=wattendence(studentname=uid,date=)
            break
            
    return uid

#face_recognize("entry")

