import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from drf_spectacular.utils import extend_schema_view

from apps.account.models import CustomUser
from apps.account.schema.auth.jwt.otp import VerifyOTPSchema
from apps.account.serializers.auth.jwt.otp import VerifyOTPSerializer
from utility.otp_code import OTPService
from utility.redis import RedisService


logger = logging.getLogger(__name__)


@extend_schema_view(
    post=VerifyOTPSchema.post(),
)
class VerifyOTPAPIView(APIView):
    permission_classes = [AllowAny]
    serializer_class = VerifyOTPSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data["phone_number"]
        otp = serializer.validated_data["otp"].strip()

        logger.info(f"OTP verification attempt for {phone}")

        redis = RedisService()

        otp_key = f"otp:{phone}"
        attempts_key = f"otp:attempts:{phone}"
        max_attempts = 3

        # 🔢 increase attempts
        current_attempts = redis.incr(attempts_key)

        if current_attempts > max_attempts:
            redis.delete(otp_key, attempts_key)
            logger.warning(f"Max OTP attempts exceeded for {phone}")

            return Response(
                {
                    "detail": "تعداد تلاش‌های مجاز به پایان رسیده. لطفاً کد جدید دریافت کنید."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 🔍 get stored OTP
        stored_otp = redis.get(otp_key)

        if not stored_otp:
            return Response(
                {"detail": "کد منقضی شده یا وجود ندارد."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if stored_otp != otp:
            remaining = max_attempts - current_attempts
            return Response(
                {"detail": f"کد نادرست است. {remaining} تلاش باقی‌مانده."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 🎉 Success → remove OTP
        redis.delete(otp_key, attempts_key)

        # → Create/get user
        user, created = CustomUser.objects.get_or_create(
            phone_number=phone,
            defaults={"is_active": True},
        )

        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)

        logger.info(f"OTP verified successfully for {phone}")

        return Response(
            {
                "access": access,
                "refresh": str(refresh),
                "detail": "ورود با موفقیت انجام شد.",
            },
            status=status.HTTP_200_OK,
        )
