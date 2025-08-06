from rest_framework import serializers


class RecommendationInputSerializer(serializers.Serializer):
    prompt = serializers.CharField()
    interest_type = serializers.CharField()

    def validate_interest_type(self, value: str):
        """Serialize interest type value"""

        if value.lower() == "video game":
            return "videogame"
        if value.lower() == "tv show":
            return "tv_show"
        return value