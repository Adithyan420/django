from django.db import models

# Create your models here.
class Reg_tbl(models.Model):
    fullname=models.CharField(max_length=50,null=True,blank=True)
    mobile_num=models.CharField(max_length=50,null=True,blank=True)
    mail=models.EmailField(null=True,blank=True)
    password=models.CharField(max_length=13,null=True,blank=True)
    

class prdct_tbl(models.Model):
    name=models.CharField(max_length=200)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    desp=models.TextField()
    image=models.ImageField(upload_to='products/')
    added_on=models.DateTimeField(auto_now_add=True)

class Cart(models.Model):
    prodct=models.ForeignKey(prdct_tbl,on_delete=models.CASCADE)
    user_mail=models.CharField(max_length=200)
    quty=models.PositiveBigIntegerField(default=1)
