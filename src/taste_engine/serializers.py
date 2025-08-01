from rest_framework import serializers


class RecommendationInputSerializer(serializers.Serializer):
    prompt = serializers.CharField()
    interest_type = serializers.CharField()

