from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from taste_engine.serializers import RecommendationInputSerializer
from taste_engine.service import RecommendationService



class RecommendationEngineView(APIView):

    def post(self, request: Request):
        input_serializer = RecommendationInputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        service = RecommendationService()
        response = service.recommend(**input_serializer.validated_data)
        return Response({"result": response})
