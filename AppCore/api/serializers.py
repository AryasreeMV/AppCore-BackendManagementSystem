from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed
from analytics.utils import log_activity
from content.models import Category, Post
from notifications.models import Notification


User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']   # no 'role': nobody can register themselves as admin

    def create(self, validated_data):
        app = self.context.get('application')
        return User.objects.create_user(application=app, **validated_data)   # create_user hashes the password


class ProfileSerializer(serializers.ModelSerializer):
    application = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'application']
        read_only_fields = ['username', 'role', 'application']


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)                  # checks the username and password
        request = self.context['request']
        app = getattr(request, 'application', None)

        # An app user may only log in through their own app's key
        if self.user.role == 'user' and app and self.user.application_id != app.id:
            raise AuthenticationFailed('This account does not belong to this application.')

        log_activity(request, 'login', self.user)
        data['user'] = ProfileSerializer(self.user).data
        return data


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class PostSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()    # shows the category name, not its id
    author = serializers.StringRelatedField()

    class Meta:
        model = Post
        fields = ['id', 'title', 'body', 'post_type', 'image', 'category', 'author', 'published_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'is_read', 'created_at']