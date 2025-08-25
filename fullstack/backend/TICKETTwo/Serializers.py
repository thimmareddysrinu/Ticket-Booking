
from django.forms import ValidationError
from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout



class RegisterSerializer(serializers.Serializer):
 password=serializers.CharField(max_length=100,write_only=True)
 class Meta:
  model=User
  fields=('username','email',"first_name",'last_name','password')


  def create(self,validated_data):
   if User.objects.filter(username=validated_data['username']).exists():
    raise ValidationError("User with this username already exists.")
   else:
     user=User.objects.create_user(
      username=validated_data['username'],
      email=validated_data['email'],
      first_name=validated_data['first_name'],
      last_name=validated_data['last_name'],
      password=validated_data['password']
     )
   return user

class LoginSerilizer(serializers.Serializer):
 username=serializers.CharField(max_length=100)
 password=serializers.CharField(max_length=100,write_only=True)


 class Meta:
  model=User
  fields=('username','password')

  def validate(self,data):
   user=authenticate(**data)
   if not user:
    raise ValidationError("Invalid Credentials")
   return data
