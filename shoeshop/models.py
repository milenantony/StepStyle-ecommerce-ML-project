from django.db import models



class customer(models.Model):
    name=models.CharField(max_length=150)

    date_of_birth=models.CharField(max_length=120)

    gender=models.CharField(max_length=120)

    house=models.CharField(max_length=150)

    street=models.CharField(max_length=120)

    city=models.CharField(max_length=120)

    state=models.CharField(max_length=120)

    phone_number=models.CharField(max_length=120)

    email=models.CharField(max_length=120)

    username=models.CharField(max_length=150)

    password=models.CharField(max_length=120)
    
    status=models.CharField(max_length=20, default='active')  # active or disabled

class SQLInjectionAttempt(models.Model):
    email=models.CharField(max_length=150)
    attempted_input=models.TextField()  # The malicious input
    attempt_type=models.CharField(max_length=50)  # login, payment, etc.
    ip_address=models.CharField(max_length=50, blank=True, null=True)
    timestamp=models.DateTimeField(auto_now_add=True)
    user_id=models.CharField(max_length=150, blank=True, null=True)  # If user exists
    details=models.TextField(blank=True, null=True)  # Additional details


from django.db import models

class adminproduct(models.Model):

    product_category = models.CharField(max_length=150)

    item_name = models.CharField(max_length=150)

    rate = models.CharField(max_length=120)

    description = models.CharField(max_length=120)

    image = models.FileField(upload_to="products/")

    qty = models.IntegerField(default=0)   # stock quantity

    size = models.CharField(max_length=120)

    def __str__(self):
        return self.item_name
    

class shoesize(models.Model):
    size=models.CharField(max_length=150)




class productpayment(models.Model):

    productname = models.CharField(max_length=150)

    rate = models.CharField(max_length=150)

    qty = models.IntegerField()   # quantity should be integer

    date = models.DateField()
    
    cardname = models.CharField(max_length=150)

    cardnumber = models.CharField(max_length=150)

    cardtype = models.CharField(max_length=150)

    cardmonth = models.CharField(max_length=150)

    cardyear = models.CharField(max_length=150)

    cvv = models.CharField(max_length=150)

    uid = models.CharField(max_length=150)

    payment_status = models.CharField(
        max_length=50,
        default="pending"
    )  
    # pending / success / failed / sql injection

    order_status = models.CharField(
        max_length=50,
        default="pending"
    )  
    # not_processed / processing / shipped / delivered

    
class feedback(models.Model):
    uid=models.CharField(max_length=150)
    feedback=models.CharField(max_length=150)
    date=models.CharField(max_length=150)


class securitynotification(models.Model):

    uid = models.IntegerField()

    message = models.CharField(max_length=255)

    level = models.CharField(max_length=20)

    date = models.DateTimeField()

    status = models.CharField(max_length=20, default="unread")