from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from analytics.utils import log_activity
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from content.models import Category, Post
from notifications.models import Notification
from .serializers import LoginSerializer, ProfileSerializer, RegisterSerializer, CategorySerializer, NotificationSerializer, PostSerializer


# class RegisterView(generics.CreateAPIView):
#     serializer_class = RegisterSerializer
#     permission_classes = [permissions.AllowAny]
#     authentication_classes = []

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['application'] = getattr(self.request, 'application', None)   # from the API key
        return context

    def perform_create(self, serializer):
        user = serializer.save()
        log_activity(self.request, 'register', user)



class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


# class LogoutView(APIView):
#     def post(self, request):
#         try:
#             RefreshToken(request.data['refresh']).blacklist()     # the refresh token can no longer be used
#         except (KeyError, TokenError):
#             return Response({'detail': 'A valid refresh token is required.'}, status=400)
#         return Response(status=204)

class LogoutView(APIView):
    def post(self, request):
        try:
            RefreshToken(request.data['refresh']).blacklist()
        except (KeyError, TokenError):
            return Response({'detail': 'A valid refresh token is required.'}, status=400)
        log_activity(request, 'logout', request.user)
        return Response(status=204)



class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user

    def perform_update(self, serializer):
        serializer.save()
        log_activity(self.request, 'profile_update', self.request.user, 'Profile updated')

# class ProfileView(generics.RetrieveUpdateAPIView):
#     serializer_class = ProfileSerializer

#     def get_object(self):
#         return self.request.user        # always the logged-in user, never someone else's id


class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    pagination_class = None                       # small list, return it all

    def get_queryset(self):
        return Category.objects.filter(application=self.request.application)


class PostListView(generics.ListAPIView):
    serializer_class = PostSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'post_type']  # ?category=1&post_type=banner
    search_fields = ['title', 'body']             # ?search=morning
    ordering_fields = ['published_at', 'title']   # ?ordering=title
    ordering = ['-published_at']                  # newest first by default

    def get_queryset(self):
        return (Post.objects
                .filter(application=self.request.application, is_published=True)
                .select_related('category', 'author'))


class PostDetailView(generics.RetrieveAPIView):
    serializer_class = PostSerializer

    def get_queryset(self):
        return Post.objects.filter(application=self.request.application, is_published=True)

    def retrieve(self, request, *args, **kwargs):
        post = self.get_object()
        log_activity(request, 'content_view', request.user, f'Post: {post.title}')
        return Response(self.get_serializer(post).data)


class BannerListView(PostListView):
    pagination_class = None

    def get_queryset(self):
        return super().get_queryset().filter(post_type='banner')


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_read']                # ?is_read=false

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user, application=self.request.application)


class NotificationReadView(APIView):
    def post(self, request, pk):
        note = get_object_or_404(Notification, pk=pk, recipient=request.user)   # only your own
        if not note.is_read:
            note.is_read = True
            note.read_at = timezone.now()
            note.save()
        return Response(NotificationSerializer(note).data)