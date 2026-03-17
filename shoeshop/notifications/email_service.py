from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from shoeshop.models import customer, adminproduct
import random
import datetime


def send_admin_security_alert(uid, ip):

    try:
        user = customer.objects.get(id=uid)
        name = user.name
        email = user.email
    except:
        name = "Unknown"
        email = "Unknown"

    subject = "🚨 StepStyle Admin Alert"

    text_content = "SQL Injection attack detected."

    html_content = f"""
    <html>
    <body style="font-family:Arial;background:#f4f4f4;padding:20px;">
        <div style="max-width:600px;margin:auto;background:white;padding:25px;border-radius:10px;">
            
            <h2 style="color:#2c3e50;">StepStyle Admin Panel</h2>
            <h3 style="color:red;">🚨 SQL Injection Blocked</h3>

            <hr>

            <h4>User Details</h4>
            <p><b>Name:</b> {name}</p>
            <p><b>Email:</b> {email}</p>

            <hr>

            <h4>Attack Details</h4>
            <p><b>Type:</b> SQL Injection</p>
            <p><b>IP:</b> {ip}</p>
            <p><b>Time:</b> {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

            <hr>

            <p style="color:green;"><b>✔ Attack blocked successfully</b></p>

            <p style="font-size:12px;color:gray;">
                StepStyle Security Monitoring System
            </p>

        </div>
    </body>
    </html>
    """

    email = EmailMultiAlternatives(
        subject,
        text_content,
        settings.EMAIL_HOST_USER,
        ["adminstepstyle@gmail.com"]
    )

    email.attach_alternative(html_content, "text/html")
    email.send()




def send_sql_attack_email(uid, ip_address="Unknown"):

    try:
        user = customer.objects.get(id=uid)
    except:
        return

    subject = "🚨 StepStyle Security Alert"

    text_content = "Suspicious activity detected on your account."

    html_content = f"""
    <html>
    <body style="font-family:Arial;background:#f4f4f4;padding:20px;">
        <div style="max-width:600px;margin:auto;background:#ffffff;padding:25px;border-radius:10px;">
            
            <h2 style="color:#2c3e50;">StepStyle Security</h2>
            <h3 style="color:red;">🚨 Suspicious Activity Detected</h3>

            <p>Hello <b>{user.name}</b>,</p>

            <p>We detected a <b>high-risk SQL injection attempt</b> during your payment.</p>

            <hr>

            <p><b>Risk Level:</b> HIGH</p>
            <p><b>IP Address:</b> {ip_address}</p>
            <p><b>Date:</b> {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>

            <hr>

            <p style="color:green;"><b>✔ Transaction blocked successfully</b></p>

            <p><b>Recommended Actions:</b></p>
            <ul>
                <li>Change your password</li>
                <li>Review account activity</li>
                <li>Contact support if needed</li>
            </ul>

            <hr>

            <p style="font-size:12px;color:gray;">
                Your account is safe. This was prevented automatically.
            </p>

        </div>
    </body>
    </html>
    """

    email = EmailMultiAlternatives(
        subject,
        text_content,
        settings.EMAIL_HOST_USER,
        [user.email]
    )

    email.attach_alternative(html_content, "text/html")
    email.send()


# ==============================
# 🎯 GENERATE ORDER ID
# ==============================
def generate_order_id():
    return f"ORD{random.randint(10000,99999)}"


# ==============================
# 🧾 BUILD PRODUCT CARDS + TOTAL
# ==============================
def build_product_cards(cart):

    cards = ""
    total = 0

    for item in cart:
        try:
            product = adminproduct.objects.get(id=item['id'])

            image_url = f"http://127.0.0.1:8000{product.image.url}"

            # ✅ FIXED HERE
            item_total = int(item['price'])

            total += item_total

            cards += f"""
            <div style="display:flex;border:1px solid #eee;border-radius:10px;padding:10px;margin-bottom:10px;background:#fafafa;">
                
                <div style="flex:0 0 80px;">
                    <img src="{image_url}" width="70" style="border-radius:8px;">
                </div>

                <div style="margin-left:15px;">
                    <p style="margin:0;font-weight:bold;">{product.item_name}</p>
                    <p style="margin:2px 0;color:#555;">Size: {product.size}</p>
                    <p style="margin:2px 0;color:#555;">Qty: {item['quantity']}</p>
                    <p style="margin:2px 0;font-weight:bold;">₹ {item_total}</p>
                </div>

            </div>
            """
        except:
            continue

    return cards, total

# ==============================
# 🎨 COMMON EMAIL TEMPLATE
# ==============================
def email_wrapper(title, subtitle, user, body_content, total, order_id, button_text=None):

    button_html = ""
    if button_text:
        button_html = f"""
        <p style="text-align:center;">
            <a href="#" style="padding:12px 25px;background:#007bff;color:white;text-decoration:none;border-radius:5px;">
                {button_text}
            </a>
        </p>
        """

    return f"""
    <html>
    <body style="font-family:Arial;background:#f4f4f4;padding:20px;">

        <div style="max-width:650px;margin:auto;background:white;border-radius:10px;overflow:hidden;">

            <!-- HEADER -->
            <div style="background:#2c3e50;color:white;padding:15px;text-align:center;">
                <h2 style="margin:0;">StepStyle</h2>
                <p style="margin:0;font-size:12px;">Premium Shoe Store</p>
            </div>

            <!-- BODY -->
            <div style="padding:20px;">
                <h3 style="color:#333;">{title}</h3>
                <p style="color:#555;">{subtitle}</p>

                <p>Hello <b>{user.name}</b>,</p>

                <p><b>Order ID:</b> {order_id}</p>

                {body_content}

                <hr>

                <h3 style="text-align:right;">Total: ₹ {total}</h3>

                {button_html}

                <p style="font-size:12px;color:gray;text-align:center;">
                    Thank you for shopping with StepStyle ❤️
                </p>
            </div>

        </div>

    </body>
    </html>
    """


# ==============================
# 💳 PAYMENT SUCCESS
# ==============================
def send_payment_success_email(user, cart):

    order_id = generate_order_id()
    cards, total = build_product_cards(cart)

    html_content = email_wrapper(
        "💳 Payment Successful",
        "Your payment has been processed successfully.",
        user,
        cards,
        total,
        order_id
    )

    email = EmailMultiAlternatives(
        "💳 StepStyle Payment Successful",
        "Payment successful",
        settings.EMAIL_HOST_USER,
        [user.email]
    )

    email.attach_alternative(html_content, "text/html")
    email.send()


# ==============================
# 📦 ORDER PLACED
# ==============================
def send_order_placed_email(user, cart):

    order_id = generate_order_id()
    cards, total = build_product_cards(cart)

    html_content = email_wrapper(
        "📦 Order Placed",
        "Your order is now being processed.",
        user,
        cards,
        total,
        order_id
    )

    email = EmailMultiAlternatives(
        "📦 StepStyle Order Placed",
        "Order placed",
        settings.EMAIL_HOST_USER,
        [user.email]
    )

    email.attach_alternative(html_content, "text/html")
    email.send()


# ==============================
# 🚚 ORDER DELIVERED
# ==============================
def send_order_delivered_email(user, cart):

    order_id = generate_order_id()
    cards, total = build_product_cards(cart)

    html_content = email_wrapper(
        "🚚 Order Delivered",
        "Your order has been delivered successfully.",
        user,
        cards,
        total,
        order_id,
        button_text="Shop Again"
    )

    email = EmailMultiAlternatives(
        "🚚 StepStyle Order Delivered",
        "Order delivered",
        settings.EMAIL_HOST_USER,
        [user.email]
    )

    email.attach_alternative(html_content, "text/html")
    email.send()


