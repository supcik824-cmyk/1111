import io

from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.parsers import JSONParser
from rest_framework.renderers import JSONRenderer


from .models import *

# class UserModel:
#     def __init__(self,username,email,password):
#         self.username = username
#         self.email = email
#         self.password = password


class UserSerializer(serializers.ModelSerializer):
    RoleID = serializers.HiddenField(default=serializers.CurrentUserDefault())
    class Meta:
        model = User
        fields = "__all__"

    def validate_Password(self, value):
        if len(value) < 8:
            raise ValidationError("Password must be at least 8 characters long.")
        return value

    def validate_Email(self, value):
        return value

    def create(self, validated_data):
        password = validated_data.get('Password')
        validated_data['Password'] = make_password(password)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        password = validated_data.get('Password', None)
        if password:
            validated_data['Password'] = make_password(password)
        return super().update(instance, validated_data)
    # Username = serializers.CharField(max_length=255)
    # Password = serializers.CharField(max_length=255)
    # Email = serializers.EmailField()
    # RoleID = serializers.PrimaryKeyRelatedField(queryset=Role.objects.all())
    #
    # def create(self, validated_data):
    #     validated_data['Password'] = make_password(validated_data['Password'])
    #     return User.objects.create(**validated_data)
    # def update(self, instance, validated_data):
    #     validated_data['Password'] = make_password(validated_data['Password'])
    #     instance.Username = validated_data.get('Username', instance.Username)
    #     instance.Password = validated_data.get('Password', instance.Password)
    #     instance.Email = validated_data.get('Email', instance.Email)
    #     instance.RoleID = validated_data.get('RoleID', instance.RoleID)
    #     instance.save()
    #     return instance


# def encode():
#     model = UserModel('admin', 'admin@mail.ru', 'admin')
#     model_sr = UserSerializer(model)
#     print(model_sr.data, type(model_sr.data), sep='\n')
#     json = JSONRenderer().render(model_sr.data)
#     print(json)
#
# def decode():
#     stream = io.BytesIO(b'{"username": "admin", "email": "admin@mail.ru", "password": "admin"}')
#     data = JSONParser().parse(stream)
#     serializer = UserSerializer(data=data)
#     serializer.is_valid()
#     print(serializer.validated_data)






class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'