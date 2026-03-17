# % -*- coding: utf-8 -*-

import cv2
import pickle
#from hostel.models import *
import datetime
import os

import time
#print(os.listdir('ml_code/database'))
label=list(os.listdir('database'))


def face_recognize(status):
    base_dir=""
    # create objects
    cam = cv2.VideoCapture(0)
    #model = cv2.createFisherFaceRecognizer()
    #model = cv2.face.FisherFaceRecognizer_create()
    model = cv2.face.LBPHFaceRecognizer_create()
    faceD = cv2.CascadeClassifier(base_dir+"haarcascade_frontalface_default.xml")

    f= open(base_dir+"cand.txt","w")
    f.write("")
    f.close()
    i=0
    flag=0

    f=open(base_dir+"candt.txt", "r")
    contents =f.read()
    print(contents)



    with open(base_dir+'model.pkl', 'rb') as f:
            ids = pickle.load(f)
    model.read(base_dir+'model.xml')
    
    frm_cnt=0

    start_time=time.time()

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
            result = model.predict(face)
            print("label:",label)
            print("result:",result)
            print("prediction:",label[int(result[0])])
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            #uid=ids[result[0]]
            try:
                uid=label[int(result[0])]
            except:
                return 0
            times= datetime.datetime.now()
         
          
            if result[1]<74:
            

                cv2.putText(frame,'{}'.format(ids[result[0]]),(x-10, y-10), cv2.FONT_HERSHEY_PLAIN,1,(0, 255, 0))
                
                

                if i>2000000000000:
                    ff= open(base_dir+"cand.txt","w")
                    ff.write("INVALID")
                    ff.close()
                    cam.release()
                    cv2.destroyAllWindows()
               
            else:

                cv2.putText(frame,'not recognized',(x-10, y-10), cv2.FONT_HERSHEY_PLAIN,1,(0, 255, 0))

        cv2.imshow("video", frame)
      


face_recognize("entry")

