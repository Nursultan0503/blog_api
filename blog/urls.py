from django.urls import path
from .views import (
    CommentDetailAPIView,
    PostCommentListCreateAPIView,
    PostDetailAPIView,
    PostListCreateAPIView,
)

urlpatterns = [
    path("posts/", PostListCreateAPIView.as_view(), name="post-list-create"),
    path("posts/<int:pk>/", PostDetailAPIView.as_view(), name="post-detail"),
    path("posts/<int:post_id>/comments/", PostCommentListCreateAPIView.as_view(), name="post-comments"),
    path("comments/<int:pk>/", CommentDetailAPIView.as_view(), name="comment-detail"),
]