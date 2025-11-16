from rest_framework import serializers
from django.contrib.auth import get_user_model
from api.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

Author = get_user_model()




class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # These are claims, you can add custom claims
        token['full_name'] = user.profile.full_name
        token['username'] = user.username
        token['email'] = user.email
        token['role'] = 'admin' if user.is_staff else 'user'
        token['bio'] = user.profile.bio
        token['image'] = str(user.profile.image)
        token['verified'] = user.profile.verified
        # ...
        return token




class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('email', 'username', 'password', 'password2')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."})

        return attrs

    def create(self, validated_data):
        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email']

        )

        user.set_password(validated_data['password'])
        user.save()

        return user


class AuthorProductInlineSerializer(serializers.Serializer):
    url = serializers.HyperlinkedIdentityField(
            view_name='books-details',
            lookup_field='pk',
            read_only=True
    )
    title = serializers.CharField(read_only=True)




class AuthorPublicSerializer(serializers.Serializer):
    authorname = serializers.CharField(read_only=True)
    id = serializers.IntegerField(read_only=True)
    other_books = serializers.SerializerMethodField(read_only=True)

    # class Meta:
    #     model = Author
    #     fields = [
    #         'authorname',
    #         'this_is_not_real',
    #         'id'
    #     ]

    def get_other_books(self, obj):
        author = obj
        my_books_qs = author.book_set.all()[:5]
        return AuthorProductInlineSerializer(my_books_qs, many=True, context=self.context).data