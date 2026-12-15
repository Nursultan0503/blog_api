from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Comment, Post
from .permissions import IsAuthorOrReadOnly
from .serializers import CommentSerializer, PostSerializer


class PostListCreateAPIView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request):
        if request.user.is_authenticated:
            queryset = Post.objects.filter(
                Q(is_published=True) | Q(author=request.user)
            ).select_related("author")
        else:
            queryset = Post.objects.filter(is_published=True).select_related("author")

        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = PostSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = PostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PostDetailAPIView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_object(self, request, pk: int) -> Post:
        post = get_object_or_404(Post.objects.select_related("author"), pk=pk)
        if not post.is_published and post.author != request.user:
            # Скрываем неопубликованные чужие/гостевые посты
            from django.http import Http404
            raise Http404("Post not found")
        self.check_object_permissions(request, post)
        return post

    def get(self, request, pk: int):
        post = self.get_object(request, pk)
        serializer = PostSerializer(post)
        return Response(serializer.data)

    def put(self, request, pk: int):
        post = self.get_object(request, pk)
        serializer = PostSerializer(post, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk: int):
        post = self.get_object(request, pk)
        serializer = PostSerializer(post, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk: int):
        post = self.get_object(request, pk)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PostCommentListCreateAPIView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return []

    def get_post(self, request, post_id: int) -> Post:
        post = get_object_or_404(Post, pk=post_id)
        if not post.is_published and post.author != request.user:
            from django.http import Http404
            raise Http404("Post not found")
        return post

    def get(self, request, post_id: int):
        post = self.get_post(request, post_id)
        comments = post.comments.filter(is_approved=True).select_related("author")
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    def post(self, request, post_id: int):
        post = self.get_post(request, post_id)
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user, post=post)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CommentDetailAPIView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def get_object(self, pk: int) -> Comment:
        comment = get_object_or_404(Comment.objects.select_related("author", "post"), pk=pk)
        self.check_object_permissions(self.request, comment)
        return comment

    def get(self, request, pk: int):
        comment = self.get_object(pk)
        serializer = CommentSerializer(comment)
        return Response(serializer.data)

    def put(self, request, pk: int):
        comment = self.get_object(pk)
        serializer = CommentSerializer(comment, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk: int):
        comment = self.get_object(pk)
        serializer = CommentSerializer(comment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk: int):
        comment = self.get_object(pk)
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)