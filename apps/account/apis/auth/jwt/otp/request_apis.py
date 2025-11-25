import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.core.exceptions import ValidationError

from apps.account.schema.auth.jwt.otp import RequestOTPSchema
from apps.account.serializers.auth.jwt.otp import RequestOTPSerializer
from apps.account.tasks.otp_tasks import generate_and_store_otp
from utility.otp_code import OTPService
from drf_spectacular.utils import extend_schema_view

logger = logging.getLogger(__name__)


@extend_schema_view(
    post=RequestOTPSchema.post(),
)
class RequestOTPAPIView(APIView):
    permission_classes = [AllowAny]
    serializer_class = RequestOTPSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data["phone_number"]
        logger.info(f"OTP request received for phone {phone}")

        # 🚀 Send Celery task to generate & store OTP
        task = generate_and_store_otp.delay(phone)

        result = task.get(timeout=10)
        otp = result["otp"]

        return Response(
            {
                "detail": "کد OTP ارسال شد.",
                "otp": otp,
                "task_id": task.id,  # Optional for debug / tracking
            },
            status=status.HTTP_200_OK,
        )
