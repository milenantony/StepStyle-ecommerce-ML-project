"""shoeshop URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from .import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('',views.first,name='first'),
    path('home',views.home,name='home'),
    path('adduserfeedbacksubmit',views.adduserfeedbacksubmit,name='adduserfeedbacksubmit'),
    path('women',views.women,name='women'),
    path('shop/<int:id>',views.shop,name='shop'),
    path('men',views.men,name='men'),
    path('cart',views.cart,name='cart'),
    path('checkout',views.checkout,name='checkout'),
    path('checkout/payment',views.checkout_payment,name='checkout_payment'),
    path('shop/addpay',views.addpay,name='addpay'),
    path('register/adduser',views.adduser,name='adduser'),
    path('viewadminpayment',views.viewadminpayment,name='viewadminpayment'),
    path('addpay',views.addpay,name='addpay'),
    path('viewadminfeedback',views.viewadminfeedback,name='viewadminfeedback'),
    path('deletefeedback/<int:id>',views.deletefeedback,name='deletefeedback'),
    path('viewusers',views.viewusers,name='viewusers'),
    path('sql-injection-attempts',views.view_sql_injection_attempts,name='view_sql_injection_attempts'),
    path('delete-sql-attempt/<int:id>',views.delete_sql_attempt,name='delete_sql_attempt'),
    path('disable-user/<int:id>',views.disable_user,name='disable_user'),
    path('enable-user/<int:id>',views.enable_user,name='enable_user'),
    path('delete-user-sql/<int:id>',views.delete_user_from_sql,name='delete_user_from_sql'),
    path('addproduct',views.addproduct,name='addproduct'),
    path('login/',views.login,name='login'),
    path('viewuserpayment',views.viewuserpayment,name='viewuserpayment'),
    path('login/addlogin',views.addlogin,name='addlogin'),
    path('register/',views.register,name='register'),
    path('products',views.products,name='products'),
    path('viewproductss',views.viewproductss,name='viewproductss'),
    path('adduserfeedback',views.adduserfeedback,name='adduserfeedback'),
    path('productdelete/<int:id>',views.productdelete,name='productdelete'),
    path('productupdate/<int:id>',views.productupdate,name='productupdate'),
    path('productupdate/edittproduct/<int:id>',views.edittproduct,name='edittproduct'),
    path('searchsize/<str:id>',views.searchsize,name='searchsize'),
    path('searchsize1/<str:id>',views.searchsize1,name='searchsize1'),
    path('dash',views.dash,name='dash'),
    path('logout/',views.logout,name='logout'),
    path('user_profile',views.user_profile,name='user_profile'),
    path('update_profile',views.update_profile,name='update_profile'),
    path('admin/', admin.site.urls),
    path('security-dashboard/', views.security_dashboard, name='security_dashboard'),
    path('security-alerts/', views.security_notifications, name='security_notifications'),
    path('mark_order_delivered/<int:id>',views.mark_order_delivered,name='mark_order_delivered'),
    path('inventory-analytics',views.inventory_analytics,name="inventory_analytics"),
    path('disable-user/<int:id>',views.disable_user,name='disable_user'),
    path("admin-users", views.admin_users, name="admin_users"),
    path("toggle-user/<int:id>", views.toggle_user_status, name="toggle_user_status"),
    path("delete-user/<int:id>", views.delete_user, name="delete_user"),
    path('mark_order_pending/<int:id>',views.mark_order_pending,name="mark_order_pending"),
    path('attack-analytics', views.attack_analytics, name='attack_analytics'),
    path('mark_order_placed/<int:id>', views.mark_order_placed, name='mark_order_placed'),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

