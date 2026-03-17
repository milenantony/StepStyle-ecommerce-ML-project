from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import redirect
# FILE UPLOAD AND VIEW
from  django.core.files.storage import FileSystemStorage
# SESSION
from django.conf import settings
from .models import *
from ML import sql_injection
from ml_code.create_db import fun1
from ml_code.train_db import train_faces
from ml_code.face_recognition import face_recognize
from django.utils import timezone
import datetime
import hashlib
import re
from django.db.models import Sum
import json
from django.db.models import Count
from .models import productpayment, customer
from .notifications.email_service import (
    send_sql_attack_email,
    send_admin_security_alert,
    send_order_placed_email,
    send_order_delivered_email,
    send_payment_success_email
)

from .notifications.slack_service import (
    slack_order_placed,
    slack_order_delivered,
    slack_sql_alert
)

from django.db.models import Q
from django.urls import reverse


def calculate_risk_score(prediction_label, suspicious_flag=False):

    if prediction_label == 'sql_injection':
        base_score = 60
    else:
        base_score = 5

    if suspicious_flag:
        base_score += 10

    risk_score = min(base_score, 100)

    if risk_score <= 30:
        level = "LOW"
    elif risk_score <= 70:
        level = "MEDIUM"
    else:
        level = "HIGH"

    return risk_score, level



# Enhanced SQL Injection Detection Helper Function
def enhanced_sql_injection_check(inp):
    """
    Balanced SQL injection detection for login/register.
    Uses light rules + ML with high threshold to avoid false positives.
    """

    if not inp or len(str(inp).strip()) == 0:
        return False

    inp_str = str(inp).strip()
    inp_lower = inp_str.lower()

    # 🔴 Only block VERY obvious injection patterns
    strong_patterns = [
        r"(\bor\b\s*\d+\s*=\s*\d+)",   # OR 1=1
        r"(union\s+select)",
        r"(drop\s+table)",
        r"(delete\s+from)",
        r"(insert\s+into)",
        r"(update\s+.*set)",
        r"(--\s*)",
    ]

    for pattern in strong_patterns:
        if re.search(pattern, inp_lower):
            print(f"[SQL INJECTION DETECTED - RULE] {inp_str}")
            return True

    # ✅ ML check with HIGH threshold
    try:
        label, prob = sql_injection.predict_with_prob(inp)

        # only block if VERY confident
        if label == "sql_injection" and prob >= 0.95:
            print(f"[SQL INJECTION DETECTED - ML] {inp_str} (prob={prob})")
            return True

    except Exception as e:
        print(f"[ML ERROR] {e}")
        return False

    return False


def first(request):
    sel=adminproduct.objects.all()

    return render(request,'index.html',{'result':sel})
def viewadminfeedback(request):
    sel=feedback.objects.all()
    sel1=customer.objects.all()
    for i in sel:
        for j in sel1:
            if str(i.uid)==str(j.id):
                i.uid=j.name
    return render(request,'admin/feedback.html',{'result':sel})
    
def deletefeedback(request, id):
    feedback.objects.filter(id=id).delete()
    return redirect('viewadminfeedback')

def viewusers(request):
    sel=customer.objects.all()
    return render(request,'admin/viewusers.html',{'result':sel})


def view_sql_injection_attempts(request):

    alerts = []

    # PAYMENT SQL ATTACKS
    payments = productpayment.objects.filter(payment_status__icontains="SQL")

    payment_count = payments.count()

    for p in payments:
        try:
            user = customer.objects.get(id=p.uid)
            name = user.name
            email = user.email
            ip = "Known User"
        except:
            name = "Unknown"
            email = ""
            ip = "Unknown"

        alerts.append({
            "user_name": name,
            "user_email": email,
            "attempted_input": p.payment_status,
            "type": "Payment Attack",
            "ip": ip,
            "timestamp": p.date
        })


    # LOGIN SQL ATTACKS
    login_attacks = SQLInjectionAttempt.objects.all()

    login_count = login_attacks.count()

    for a in login_attacks:

        if a.user_id:
            try:
                user = customer.objects.get(id=a.user_id)
                name = user.name
                email = user.email
            except:
                name = "Unknown"
                email = a.email
        else:
            name = "Anonymous"
            email = a.email

        alerts.append({
            "user_name": name,
            "user_email": email,
            "attempted_input": a.attempted_input,
            "type": "Login Attack",
            "ip": a.ip_address,
            "timestamp": a.timestamp
        })


    total_attacks = payment_count + login_count

    blocked_users = customer.objects.filter(status="disabled").count()

    context = {
        "result": alerts,
        "total_attacks": total_attacks,
        "login_count": login_count,
        "payment_count": payment_count,
        "blocked_users": blocked_users
    }

    return render(request,"admin/sql_alerts.html",context)

def delete_sql_attempt(request, id):
    from .models import SQLInjectionAttempt
    SQLInjectionAttempt.objects.filter(id=id).delete()
    return redirect('view_sql_injection_attempts')

def disable_user(request,id):

    user = customer.objects.get(id=id)

    user.status = "disabled"
    user.save()

    return redirect('admin_users')

def enable_user(request, id):
    user = customer.objects.get(id=id)
    user.status = 'active'
    user.save()
    return redirect('view_sql_injection_attempts')

def delete_user_from_sql(request, id):
    customer.objects.filter(id=id).delete()
    return redirect('view_sql_injection_attempts')
    
def shop(request,id):
    sel=adminproduct.objects.get(id=id)

    return render(request,'product-detail.html',{'result':sel})
def dash(request):
    return render(request,'admin/index.html')
def addproduct(request):
    sel1=shoesize.objects.all()

    return render(request,'admin/addproduct.html',{'res':sel1})
def home(request):
    sel=adminproduct.objects.all()

    return render(request,'index.html',{'result':sel})

def cart(request):
    return render(request,'cart.html')

def checkout(request):
    return render(request,'checkout.html')

def checkout_payment(request):

    print("CHECKOUT PAY CALLED")

    if request.method == "POST":

        import json

        cardname = request.POST.get('cardname', '')
        cardnumber = request.POST.get('cardnumber', '')
        cvv_val = request.POST.get('cvv', '')

        is_suspicious = False
        rule_attack_detected = False

        strong_sql_patterns = [
            r"\bor\b\s*1\s*=\s*1",
            r"union\s+select",
            r"--",
            r"/\*.*\*/",
        ]

        combined_text = f"{cardname} {cardnumber}".lower()

        for pattern in strong_sql_patterns:
            if re.search(pattern, combined_text):
                rule_attack_detected = True
                break

        # ML prediction
        a_check, prob_a = sql_injection.predict_with_prob(cardname)

        if cardnumber.isdigit():
            b_check = "no_sql_injection"
            prob_b = 0.0
        else:
            b_check, prob_b = sql_injection.predict_with_prob(cardnumber)

        # validation
        if (
            cardname.isdigit() or
            len(cardnumber) < 13 or len(cardnumber) > 16 or
            not cardnumber.isdigit()
        ):
            is_suspicious = True

        if not cvv_val.isdigit() or len(cvv_val) not in (3, 4):
            is_suspicious = True

        cardmonth_val = request.POST.get('cardmonth', '')
        if not cardmonth_val.isdigit() or not (1 <= int(cardmonth_val) <= 12):
            is_suspicious = True

        cardyear_val = request.POST.get('cardyear', '')
        current_year = datetime.datetime.now().year

        if (
            not cardyear_val.isdigit()
            or int(cardyear_val) < current_year
            or int(cardyear_val) > current_year + 15
        ):
            is_suspicious = True

        # risk scoring
        risk_a, level_a = calculate_risk_score(a_check, is_suspicious)
        risk_b, level_b = calculate_risk_score(b_check, is_suspicious)

        risk_score = max(risk_a, risk_b)

        if rule_attack_detected:
            alert_level = "HIGH"
        elif "HIGH" in (level_a, level_b):
            alert_level = "HIGH"
        elif is_suspicious or "MEDIUM" in (level_a, level_b):
            alert_level = "MEDIUM"
        else:
            alert_level = "LOW"

        uid = request.session.get('uid')



# 🔴 HIGH
        if alert_level == "HIGH":

            uid = request.session.get('uid')
            ip = request.META.get('REMOTE_ADDR')

            user = None

            if uid:
                try:
                    user = customer.objects.get(id=uid)
                except:
                    user = None

                # save attack
                payment = productpayment(
                    productname="Attack Attempt",
                    date=timezone.now(),
                    cardname=cardname,
                    cardnumber=cardnumber,
                    rate=0,
                    cardtype=request.POST.get('optradio'),
                    cardyear=request.POST.get('cardyear'),
                    cardmonth=request.POST.get('cardmonth'),
                    cvv="N/A",
                    qty=0,
                    uid=uid,
                    payment_status='sql',
                    order_status='pending'
                )
                payment.save()

                securitynotification.objects.create(
                    uid=uid,
                    message="SQL Injection attack blocked during checkout payment",
                    level="HIGH",
                    date=timezone.now()
                )

            # ⭐ EMAIL ALERTS
            send_sql_attack_email(uid, ip)
            send_admin_security_alert(uid, ip)

            # ⭐ SLACK ALERT
            if user:
                slack_sql_alert(user, ip)
            else:
                from .notifications.slack_service import send_slack_message
                send_slack_message(f"""
        🚨 SQL Injection Attempt (Anonymous)
        IP: {ip}
        """)

            # ✅ KEEP THIS INSIDE BLOCK
            request.session['last_risk_score'] = risk_score
            request.session['last_alert_level'] = alert_level
            request.session['last_confidence'] = max(prob_a, prob_b)

            return render(request, 'checkout.html', {
                'status': 'SQL INJECTION DETECTED'
            })


     # 🟡 MEDIUM
        if alert_level == "MEDIUM":
            
            if uid:
                securitynotification.objects.create(
                    uid=uid,
                    message="Suspicious payment attempt detected",
                    level="MEDIUM",
                    date=datetime.datetime.now()
                )

            request.session['last_risk_score'] = risk_score
            request.session['last_alert_level'] = alert_level
            request.session['last_confidence'] = max(prob_a, prob_b)

            return render(request, 'checkout.html', {
                'status': 'Invalid payment details'
            })

        # 🟢 LOW

        request.session['last_risk_score'] = risk_score
        request.session['last_alert_level'] = alert_level
        request.session['last_confidence'] = max(prob_a, prob_b)

        optradio = request.POST.get('optradio')
        cardyear = request.POST.get('cardyear')
        cardmonth = request.POST.get('cardmonth')

        cvv = hashlib.md5(cvv_val.encode('utf-8')).hexdigest()

        cart_data = request.POST.get('cartData', '[]')
        cart = json.loads(cart_data)

        date = datetime.datetime.now()

        if not uid:
            return redirect('login')

        for item in cart:

            try:

                

                payment = productpayment(
                    productname=item['id'],
                    date=date,
                    cardname=cardname,
                    cardnumber=cardnumber,
                    rate=float(item['price']) * int(item['quantity']),
                    cardtype=optradio,
                    cardyear=cardyear,
                    cardmonth=cardmonth,
                    cvv=cvv,
                    qty=item['quantity'],
                    uid=uid,
                    payment_status='success',
                    order_status='pending'
                )

                payment.save()
                user = customer.objects.get(id=uid)
                send_payment_success_email(user,cart)
                total = sum([int(i['price']) for i in cart])
                slack_order_placed(user, total)

            except adminproduct.DoesNotExist:
                continue

        if uid:
            securitynotification.objects.create(
                uid=uid,
                message="Checkout payment completed securely",
                level="LOW",
                date=datetime.datetime.now()
            )

        return redirect(reverse('viewuserpayment') + '?payment_success=true')

    return redirect('checkout')

def adduserfeedback(request):
    sel=feedback.objects.filter(uid=request.session['uid'])

    return render(request,'feedback.html',{'result':sel})

def viewuserpayment(request):

    uid = request.session.get('uid')

    if not uid:
        return redirect('login')

    orders = productpayment.objects.filter(
        uid=uid,
        payment_status='success'
    ).order_by('-date')

    filter_type = request.GET.get('filter')

    if filter_type == "placed":
        orders = orders.filter(order_status="placed")

    elif filter_type == "delivered":
        orders = orders.filter(order_status="delivered")

    elif filter_type == "pending":
        orders = orders.filter(order_status="pending")

    for order in orders:

        try:
            product = adminproduct.objects.get(id=order.productname)

            order.pname = product.item_name
            order.pimage = product.image
            order.psize = product.size

        except adminproduct.DoesNotExist:

            order.pname = "Unknown"
            order.pimage = ""
            order.psize = ""

    return render(request,"viewpayment.html",{"result":orders})

from .models import productpayment, adminproduct, customer

def viewadminpayment(request):

    orders = productpayment.objects.filter(payment_status='success').order_by('-date')

    total_orders = orders.count()
    pending_orders = orders.filter(order_status__iexact='pending').count()
    placed_orders = orders.filter(order_status__iexact='placed').count()

    delivered_orders = orders.filter(order_status__iexact='delivered').count()

    total_revenue = 0
    delivered_revenue = 0
    pending_revenue = 0

    for order in orders:

        try:
            product = adminproduct.objects.get(id=order.productname)
            order.pname = product.item_name
            order.pimage = product.image
        except:
            order.pname = "Unknown"
            order.pimage = ""

        try:
            user = customer.objects.get(id=order.uid)
            order.username = user.name
        except:
            order.username = "Unknown"

        try:
            price = float(order.rate)
        except:
            price = 0

        total_revenue += price

        if order.order_status.lower() == "delivered":
            delivered_revenue += price
        else:
            pending_revenue += price

    context = {
        'result': orders,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'placed_orders': placed_orders,
        'delivered_orders': delivered_orders,
        'total_revenue': total_revenue,
        'delivered_revenue': delivered_revenue,
        'pending_revenue': pending_revenue
    }

    return render(request,'admin/orders.html',context)


# MARK ORDER PENDING
def mark_order_pending(request,id):
    order = productpayment.objects.get(id=id)
    order.order_status = "pending"
    order.save()
    return redirect('viewadminpayment')

def login(request):
    return render(request,'login.html')
def women(request):
    sel=adminproduct.objects.filter(product_category='Women')
    sel1=shoesize.objects.all()
    return render(request,'women.html',{'result':sel,'res':sel1})
    
    
def searchsize(request,id):
    sel=adminproduct.objects.filter(size=id,product_category='Women')
    sel1=shoesize.objects.all()
    return render(request,'women1.html',{'result':sel,'res':sel1})
def men(request):
    sel=adminproduct.objects.filter(product_category='Men')
    sel1=shoesize.objects.all()

    return render(request,'men.html',{'result':sel,'res':sel1})
    
def searchsize1(request,id):
    sel=adminproduct.objects.filter(size=id,product_category='Men')
    sel1=shoesize.objects.all()

    return render(request,'men1.html',{'result':sel,'res':sel1})
def register(request):
    return render(request,'register.html')
    
def viewproductss(request):
    sel=adminproduct.objects.all()
    return render(request,'admin/viewproduct.html',{'result':sel})
    
def productdelete(request,id):
    sel=adminproduct.objects.get(id=id)
    sel.delete()
    return redirect(viewproductss)
def productupdate(request,id):
    sel=adminproduct.objects.get(id=id)
    sel1=shoesize.objects.all()
    return render(request,'admin/updateproduct.html',{'result':sel,'res':sel1})
    
def adduser(request):
    if request.method=="POST":
        # extract fields
        name=request.POST.get('name')
        email=request.POST.get('email')
        phone_number=request.POST.get('phone_number')
        dob=request.POST.get('dob')
        gender=request.POST.get('gender')
        house=request.POST.get('house')
        street=request.POST.get('street')
        city=request.POST.get('city')
        state=request.POST.get('state')
        username=request.POST.get('username')
        password=request.POST.get('password')
        
        # Check for SQL Injection in registration fields
        inputs_to_check = {
            'name': name, 'email': email, 'username': username, 
            'house': house, 'street': street, 'city': city, 'state': state
        }
        
        is_injection = False
        threats = []
        for field, value in inputs_to_check.items():
            if enhanced_sql_injection_check(value) == 'sql_injection':
                is_injection = True
                threats.append(f"{field}: {value}")
        
        if is_injection:
            SQLInjectionAttempt.objects.create(
                email=email,
                attempted_input=" | ".join(threats),
                attempt_type='Registration Injection',
                ip_address=request.META.get('REMOTE_ADDR'),
                details="Registration blocked due to malicious input"
            )
            return render(request, 'register.html', {'status': 'Registration Failed: Invalid characters removed for security.'})

        # Regular Registration Logic
        if customer.objects.filter(email=email).exists():
             return render(request, 'register.html', {'status': 'Email already exists'})
             
        donor=customer(name=name,email=email,city=city,state=state,username=username,phone_number=phone_number,gender=gender,house=house,date_of_birth=dob,password=password,street=street)
        donor.save()
        
        # Face ID Registration
        try:
            # Capture face images for the new user
            fun1(str(donor.id))
            # Retrain model with new data
            train_faces()
        except Exception as e:
            print(f"Face registration warning: {e}")

        msg="Registration Completed"
        return render(request,'login.html',{'status':msg})
        
    return redirect('register')
        

def products(request):

    if request.method=="POST":
        product_category=request.POST.get('product_category')
        item_name=request.POST.get('item_name')
        rate=request.POST.get('rate')
        description=request.POST.get('description')
        size=request.POST.get('size')
        qty=request.POST.get('qty')
        myfile=request.FILES['image']
        fs= FileSystemStorage()
        filename=fs.save(myfile.name,myfile)
        org=adminproduct(product_category=product_category,size=size,item_name=item_name,rate=rate,description=description,qty=qty,image=myfile)
        org.save()
        sel1=shoesize.objects.all()
        return render(request,'admin/addproduct.html',{'status':'Successfully Added','res':sel1})
                
        
       
def edittproduct(request, id):
    if request.method == "POST":
        # Fetch the existing object instance
        org = adminproduct.objects.get(id=id)
        
        # Update text fields
        org.product_category = request.POST.get('product_category')
        org.item_name = request.POST.get('item_name')
        org.rate = request.POST.get('rate')
        org.description = request.POST.get('description')
        org.size = request.POST.get('size')
        org.qty = request.POST.get('qty')
        
        # Update image only if a new one is uploaded
        if 'image' in request.FILES and request.FILES['image']:
            myfile = request.FILES['image']
            fs = FileSystemStorage()
            filename = fs.save(myfile.name, myfile)
            org.image = filename
            
        org.save()
        return redirect('viewproductss')
        
    return redirect('products')
                
        
       
def adduserfeedbacksubmit(request):

    if request.method=="POST":
        feedback1=request.POST.get('feedback')
        uid=request.session['uid']
        date=datetime.date.today()
        org=feedback(feedback=feedback1,date=date,uid=uid)
        org.save()
        
        # Fetch updated feedbacks to display
        sel=feedback.objects.filter(uid=request.session['uid'])
        
        return render(request,'feedback.html',{'status':'Successfully Added', 'result': sel})
                
        
       
def addlogin(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # 1. Admin Bypass - Check Admin Credentials FIRST to prevent lockout
        if email == 'admin@gmail.com' and password == 'admin123':
            request.session['logintdetail'] = email
            request.session['admin'] = 'admin'
            return redirect('dash') # Admin usually goes to dashboard
            
        # 2. Enhanced SQL Injection Check for non-admin users
        is_sql_injection = False
        threat_details = []
        
        # Helper to check result since function returns string or boolean depending on implementation
        def check_result(res):
            return res == 'sql_injection' or res is True

        if check_result(enhanced_sql_injection_check(email)):
            is_sql_injection = True
            threat_details.append(f"Email field injection: {email}")
            
        if check_result(enhanced_sql_injection_check(password)):
            is_sql_injection = True
            threat_details.append("Password field injection") 
            
        if is_sql_injection:
            # Log the attempt
            user_id = None
            try:
                # specific check to see if the email belongs to a real user to link the ID
                u = customer.objects.filter(email=email).first()
                if u:
                    user_id = u.id
                    # AUTO-BLOCK USER ON SQL INJECTION ATTEMPT
                    u.status = 'disabled'
                    u.save()
            except:
                pass
                
            SQLInjectionAttempt.objects.create(
                email=email,
                attempted_input=" | ".join(threat_details),
                attempt_type='Login Injection',
                ip_address=request.META.get('REMOTE_ADDR'),
                user_id=user_id,
                details="Blocked user due to SQL Injection attempt" if user_id else "Anonymous attempt blocked"
            )
            
            return render(request, 'login.html', {'status': 'Security Alert: Suspicious activity detected. Your IP has been logged.'})

        # Check user
        userdetails = customer.objects.filter(email=email).last()
        
        if userdetails:
            # Check if blocked
            if userdetails.status == 'disabled':
                return render(request, 'login.html', {'status': 'Your account has been disabled due to suspicious activity. Please contact support.'})
                
            if userdetails.password == password:
                # Successful login credentials, now check Face ID
                try:
                    recognized_uid = face_recognize('login')
                    
                    # Check if recognized face matches the logging-in user
                    # Note: recognized_uid might be string, userdetails.id is int/long
                    if str(recognized_uid) == str(userdetails.id):
                        request.session['uid'] = userdetails.id
                        request.session['uname'] = userdetails.name
                        request.session['uemail'] = email
                        request.session['user'] = 'user'
                        return redirect('home')
                    else:
                        return render(request, 'login.html', {'status': 'Face verification failed: Identity does not match.'})
                except Exception as e:
                    print(f"Face verification error: {e}")
                    return render(request, 'login.html', {'status': 'Face verification error. Camera might be unavailable.'})
            else:
                return render(request, 'login.html', {'status': 'Invalid Credentials'})
        else:
             return render(request, 'login.html', {'status': 'Invalid Credentials'})
             
    return render(request, 'login.html')


def logout(request):
    session_keys = list(request.session.keys())
    for key in session_keys:
        del request.session[key]
    return redirect(first) 
    
    
    
def addpay(request):

    print("ADD PAY CALLED")

    if request.method == "POST":

        name = request.POST.get('pid')
        cardname = request.POST.get('cardname', '')
        cardnumber = request.POST.get('cardnumber', '')
        cvv_val = request.POST.get('cvv', '')

        is_suspicious = False
        rule_attack_detected = False

        strong_sql_patterns = [
            r"\bor\b\s*1\s*=\s*1",
            r"union\s+select",
            r"--",
            r"/\*.*\*/",
            r"\bdrop\s+table\b",
        ]

        combined_text = f"{cardname} {cardnumber}".lower()

        for pattern in strong_sql_patterns:
            if re.search(pattern, combined_text):
                rule_attack_detected = True
                break

        # ML prediction
        a_check, prob_a = sql_injection.predict_with_prob(cardname)

        if cardnumber.isdigit():
            b_check = "no_sql_injection"
            prob_b = 0.0
        else:
            b_check, prob_b = sql_injection.predict_with_prob(cardnumber)

        # validation
        if (
            cardname.isdigit() or
            len(cardnumber) < 13 or len(cardnumber) > 16 or
            not cardnumber.isdigit()
        ):
            is_suspicious = True

        if not cvv_val.isdigit() or len(cvv_val) not in (3, 4):
            is_suspicious = True

        # risk scoring
        risk_a, level_a = calculate_risk_score(a_check, is_suspicious)
        risk_b, level_b = calculate_risk_score(b_check, is_suspicious)

        risk_score = max(risk_a, risk_b)

        if rule_attack_detected:
            alert_level = "HIGH"
        elif "HIGH" in (level_a, level_b):
            alert_level = "HIGH"
        elif is_suspicious:
            alert_level = "MEDIUM"
        else:
            alert_level = "LOW"

        uid = request.session.get('uid')

        # 🔴 HIGH
# 🔴 HIGH
        if alert_level == "HIGH":

            uid = request.session.get('uid')

            if uid:
                user = customer.objects.get(id=uid) 
                payment = productpayment(
                    productname=name,
                    date=datetime.datetime.now(),
                    cardname=cardname,
                    cardnumber=cardnumber,
                    rate=0,
                    cardtype=request.POST.get('optradio'),
                    cardyear=request.POST.get('cardyear'),
                    cardmonth=request.POST.get('cardmonth'),
                    cvv="N/A",
                    qty=0,
                    uid=uid,
                    payment_status='sql',
                    order_status='pending'
                )

                payment.save()

                securitynotification.objects.create(
                    uid=uid,
                    message="SQL Injection attack blocked during product payment",
                    level="HIGH",
                     date=timezone.now() 
                )

                # ⭐ EMAIL ALERT
                ip = request.META.get('REMOTE_ADDR')
                send_sql_attack_email(uid, ip)
                send_admin_security_alert(uid, ip)
                slack_sql_alert(user, ip)

            request.session['last_risk_score'] = risk_score
            request.session['last_alert_level'] = alert_level
            request.session['last_confidence'] = max(prob_a, prob_b)

            sel_prod = adminproduct.objects.get(id=name)

            return render(request, 'product-detail.html', {
                'result': sel_prod,
                'status': 'SQL INJECTION DETECTED'
            })
        
        # 🟡 MEDIUM
        if alert_level == "MEDIUM":

            if uid:
                securitynotification.objects.create(
                    uid=uid,
                    message="Suspicious payment input detected",
                    level="MEDIUM",
                    date=datetime.datetime.now()
                )

                payment = productpayment(
                    productname=name,
                    date=datetime.datetime.now(),
                    cardname=cardname,
                    cardnumber=cardnumber,
                    rate=0,
                    cardtype=request.POST.get('optradio'),
                    cardyear=request.POST.get('cardyear'),
                    cardmonth=request.POST.get('cardmonth'),
                    cvv="N/A",
                    qty=0,
                    uid=uid,
                    payment_status='Failed'
                )
                payment.save()

            request.session['last_risk_score'] = risk_score
            request.session['last_alert_level'] = alert_level
            request.session['last_confidence'] = max(prob_a, prob_b)

            sel_prod = adminproduct.objects.get(id=name)

            return render(request, 'product-detail.html', {
                'result': sel_prod,
                'status': 'Invalid payment details'
            })

        # 🟢 LOW

        request.session['last_risk_score'] = risk_score
        request.session['last_alert_level'] = alert_level
        request.session['last_confidence'] = max(prob_a, prob_b)

        amount = int(request.POST.get('rate'))
        quantity = int(request.POST.get('quantity', 1))
        cart_data = [{
                "id": name,
                "quantity": quantity,
                "price": amount
            }]
        total = amount
        cvv = hashlib.md5(cvv_val.encode('utf-8')).hexdigest()

        uid = request.session['uid']
        date = datetime.datetime.now()

        payment = productpayment(
            productname=name,
            date=date,
            cardname=cardname,
            cardnumber=cardnumber,
            rate=amount * quantity,
            cardtype=request.POST.get('optradio'),
            cardyear=request.POST.get('cardyear'),
            cardmonth=request.POST.get('cardmonth'),
            cvv=cvv,
            qty=quantity,
            uid=uid,
            payment_status='success',
            order_status='pending'
        )

        payment.save()

        user = customer.objects.get(id=uid)
        send_payment_success_email(user, cart_data)
        slack_order_placed(user, total)

        if uid:
            securitynotification.objects.create(
                uid=uid,
                message="Secure payment completed successfully",
                level="LOW",
                 date=timezone.now() 
            )

        return redirect(reverse('home') + f'?purchased_pid={name}')    
    
def user_profile(request):
    if 'uid' not in request.session:
        return redirect('login')
    
    uid = request.session['uid']
    try:
        user = customer.objects.get(id=uid)
    except customer.DoesNotExist:
        return redirect('logout')

    return render(request, 'user_profile.html', {'user': user})

def update_profile(request):
    if 'uid' not in request.session:
        return redirect('login')
    
    if request.method == "POST":
        uid = request.session['uid']
        try:
            user = customer.objects.get(id=uid)
        except customer.DoesNotExist:
            return redirect('logout')
        
        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.phone_number = request.POST.get('phone_number')
        user.password = request.POST.get('password')
        
        user.save()
        
        return render(request, 'user_profile.html', {'user': user, 'status': 'Profile Updated Successfully'})
    
    return redirect('user_profile')


def security_dashboard(request):

    uid = request.session.get('uid')

    if not uid:
        return redirect('login')

    payments = productpayment.objects.filter(uid=uid)

    total = payments.count()

    # safe payments
    success = payments.filter(payment_status='success').count()

    # medium alerts (validation failures)
    medium = payments.filter(payment_status='Failed').count()

    # SQL attacks
    attacks = payments.filter(payment_status='sql').count()

    context = {
        "total": total,
        "success": success,
        "medium": medium,
        "attacks": attacks
    }

    return render(request,'security-dashboard.html',context)

def security_notifications(request):

    uid = request.session.get('uid')

    notifications = securitynotification.objects.filter(
        uid=uid,
        level__in=["HIGH","MEDIUM"]
    ).order_by('-date')

    return render(request,"security-notifications.html",
    {"notifications":notifications})


def mark_order_delivered(request,id):

    order = productpayment.objects.get(id=id)

    if order.order_status != "delivered":

        product = adminproduct.objects.get(id=order.productname)

        ordered_qty = int(order.qty)

        product.qty -= ordered_qty

        if product.qty < 0:
            product.qty = 0

        product.save()

        order.order_status = "delivered"
        order.save()
        user = customer.objects.get(id=order.uid)
        send_order_delivered_email(user, [
            {"id": order.productname, "quantity": order.qty, "price": order.rate}
        ])
        slack_order_delivered(user)

    return redirect('viewadminpayment')


def inventory_analytics(request):

    products = adminproduct.objects.all()

    total_products = products.count()
    low_stock = products.filter(qty__lte=5, qty__gt=0).count()
    out_of_stock = products.filter(qty=0).count()

    # Sales per product
    sales = (
        productpayment.objects
        .values('productname')
        .annotate(total_sold=Sum('qty'))
        .order_by('-total_sold')
    )

    labels = []
    data = []

    for s in sales:
        try:
            p = adminproduct.objects.get(id=s['productname'])
            labels.append(p.item_name)
            data.append(s['total_sold'])
        except:
            pass

    top_product = labels[0] if labels else "N/A"

    context = {
        "total_products": total_products,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
        "top_product": top_product,
        "chart_labels": json.dumps(labels),
        "chart_data": json.dumps(data)
    }

    return render(request,"admin/inventory-analytics.html",context)

def viewproduct(request):

    products = adminproduct.objects.all()

    total_products = products.count()

    low_stock = products.filter(qty__lte=5, qty__gt=0).count()

    out_of_stock = products.filter(qty=0).count()

    # Example logic for top selling (based on orders)
    from django.db.models import Sum
    from .models import productpayment

    top_product = (
        productpayment.objects
        .values('productname')
        .annotate(total_sold=Sum('qty'))
        .order_by('-total_sold')
        .first()
    )

    top_product_name = "N/A"

    if top_product:
        try:
            p = adminproduct.objects.get(id=top_product['productname'])
            top_product_name = p.item_name
        except:
            pass

    context = {
        "result": products,
        "total_products": total_products,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
        "top_product": top_product_name
    }

    return render(request,"admin/viewproduct.html",context)


def delete_user(request,id):

    user = customer.objects.get(id=id)
    user.delete()

    return redirect('admin_users')


def admin_users(request):

    users = customer.objects.all()
    user_data = []

    for u in users:

        uid_value = str(u.id)

        sql_count = productpayment.objects.filter(
            uid=uid_value,
            payment_status__icontains="SQL"
        ).count()

        medium_count = productpayment.objects.filter(
            uid=uid_value,
            payment_status__icontains="failed"
        ).count()

        user_data.append({
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "phone_number": u.phone_number if u.phone_number else "N/A",
            "sql_count": sql_count,
            "medium_count": medium_count,
            "status": getattr(u, "status", "active")
        })

    return render(request, "admin/viewusers.html", {"result": user_data})

def toggle_user_status(request,id):

    user = customer.objects.get(id=id)

    if user.status == "active":
        user.status = "disabled"
    else:
        user.status = "active"

    user.save()

    return redirect('admin_users')

from django.db.models import Count
from django.utils import timezone


def attack_analytics(request):

    today = timezone.now().date()

    # SQL attacks today
    attacks_today = productpayment.objects.filter(
        payment_status='sql',
        date=today
    ).count()

    # Top attacking users
    top_users = (
        productpayment.objects
        .filter(payment_status='sql')
        .values('uid')
        .annotate(count=Count('id'))
        .order_by('-count')[:5]
    )

    labels = []
    data = []

    for u in top_users:

        try:
            user = customer.objects.get(id=u['uid'])
            labels.append(user.name)
            data.append(u['count'])
        except:
            labels.append("Unknown")
            data.append(u['count'])

    # risk distribution
    low = productpayment.objects.filter(payment_status='success').count()
    medium = productpayment.objects.filter(payment_status='Failed').count()
    high = productpayment.objects.filter(payment_status='sql').count()

    context = {
        "attacks_today": attacks_today,
        "user_labels": json.dumps(labels),
        "user_data": json.dumps(data),
        "risk_data": json.dumps([low, medium, high])
    }

    return render(request,"admin/security-analytics.html",context)

def mark_order_placed(request, id):

    from .notifications.email_service import send_order_placed_email
    from .models import customer

    order = productpayment.objects.get(id=id)

    # avoid duplicate email
    if order.order_status != "placed":

        order.order_status = "placed"
        order.save()

        # send email
        user = customer.objects.get(id=order.uid)

        send_order_placed_email(user, [
        {"id": order.productname, "quantity": order.qty, "price": order.rate}
        
        ])

    return redirect('viewadminpayment')