from django.shortcuts import render,redirect
from django.http import HttpResponse
from .models import*
from .forms import prdct_form
from django.shortcuts import get_object_or_404
import razorpay

# Create your views here.
def index(request):
    # dict={
    #     'name':'anu mol',
    #     'age': 20

    # }
        # dict={
        #         'studs':['athul','anu','rahul','niyas']
        # }
        return render(request,'index.html')

def reg_view(request):
        if request.method=='POST':
                full_name=request.POST.get('name')
                mobile_num=request.POST.get('mobile')
                email=request.POST.get('Email')
                password=request.POST.get('password')
                #save the db
                obj=Reg_tbl.objects.create(
                    fullname= full_name ,
                    mobile_num=mobile_num,
                    mail=email,
                    password=password   
                )
                obj.save()
                return redirect('login_view')

        return render(request,'register.html')

def about_view(request):
        return render (request,'about.html')
ADMIN_EMAIL='admin@gmail.com'
ADMIN_PWD='admin123'

def admin_home(request):
    return render(request,'admin_home.html')

def user_home(request):
    return render(request,'user_home.html')

def login_view(request):
    if request.method=='POST':
        mail=request.POST.get('email')
        pwd=request.POST.get('pass')
        #admin login
        if mail==ADMIN_EMAIL and pwd==ADMIN_PWD:
            request.session['role']='admin'
            request.session['mail']=mail
            return redirect('admin_home')
        #user login
        obj=Reg_tbl.objects.filter(mail=mail,password=pwd)
        if obj.exists():
            user=obj.first()
            request.session['role']='user'
            request.session['mail']=user.mail
            request.session['user_id']=user.id
            return redirect('user_home')
        else:
            msg='invalid mail and password'
            return render(request,'login.html',{'msg':msg})
    return render(request,'login.html')



def contact_view(request):
        return render (request,'contact.html')


def logout_view(request):
      request.session.flush()
      return redirect('login_view')


def prdct_list_admin(request):
      prdcts=prdct_tbl.objects.all()
      return render(request,'prdct_list_admin.html',{'prdcts':prdcts})


def upload_prdct(request):
      if request.method=='POST':
            form=prdct_form(request.POST,request.FILES)
            if form.is_valid():
                  form.save()
                  return redirect('prdct_list_admin')    
      else :
            form=prdct_form()
      return render (request,'upload.html',{'form':form})
 

def delete_product(request,product_id):
      prdct=prdct_tbl.objects.filler(id=product_id)
      if prdct.exists():
            prdct.delete()
      return redirect('prdct_list_admin')
            
def update_product (request,product_id):
      prdct=prdct_tbl.objects.filter(id=product_id).first()
      if not prdct:
            return redirect('prdct_list_admin')
      if request.method=='POST':
            form=prdct_form(request.POST,request.FILES,instance=prdct)
            if form.is_valid():
                form.save()
            return redirect('prdct_list_admin')
      else:
        form=prdct_form(instance=prdct)
      return render(request,'update_prdct.html',{'form':form})


 
def prdct_list_user(request):
            prdcts=prdct_tbl.objects.all()
            return render (request,'prdct_list_user.html',{'prdcts':prdcts})



def view_cart(request):
      user_mail=request.session['mail']
      cart_items=Cart.objects.filter(user_mail=user_mail)
      for item in cart_items:
            item.subtotal=item.prodct.price*item.quty
      total=sum(item.subtotal for items in cart_items)
      client=razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
      razorpay_amount=int(total*100)
      payment=client.order.create({
            "amount":razorpay_amount,
            "currency":"INR",
            "payment_capture":"1"
      })

      context={
            'cart_items':cart_items,
            'total':total,
            'razorpay_key_id':settings.RAZORPAY_KEY_ID,
             'razorpay_order_id':payment['id'],
             'razorpay_amount':razorpay_amount,
             'currency':'INR'


      }
      return render (request,'cart.html',context)




def add_to_cart(request,product_id):
      if request.method=='POST':
            prdct=prdct_tbl.objects.get(id=product_id)
            user_mail=request.session['mail']
            cart_item,created=Cart.objects.get_or_create(prodct=prdct,user_mail=user_mail)
            if not created:
                  cart_item.quty+=1
                  cart_item.save()
            send_add_to_cart_email(user_mail,prdct.name)
            return redirect('view_cart')


def update_quty(request,cart_id,action):
      cart_item=get_object_or_404(Cart,id=cart_id)
      if action=='increase':
            cart_item.quty+=1
      elif action=='decrease' and cart_item.quty>1:
            cart_item.quty-=1
      cart_item.save()
      return redirect('view_cart')

def remove_cart_item(request,cart_id):
      cart_item=get_object_or_404(Cart,id=cart_id)
      cart_item.delete()
      return redirect('view_cart')


from django.conf import settings
from django.core.mail import send_mail

def send_add_to_cart_email(user_email,product_name):
      subject='product Added to cart'
      message=f'you have successfully added "{product_name}" to your cart'
      from_email=settings.EMAIL_HOST_USER
      recipent_list=[user_email]
      send_mail(subject,message,from_email,recipent_list,fail_silently=False)

