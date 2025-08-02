import os
from typing import List
import boto3
import time
import json
import requests
from taste_engine import types_parameters
from urllib.parse import quote



class RecommendationService:

    def __init__(self):
        self.bedrock = boto3.client("bedrock-runtime")
        self.qloo_url = os.environ.get("QLOO_URL")
        self.qloo_headers = {"accept": "application/json", "X-Api-Key": os.environ.get("QLOO_API_KEY")}


    def call_claude(self, prompt: str, model_version: int = 4) -> str:
        """
        Calls Claude 3 Haiku via AWS Bedrock. If a system prompt is given, it is prepended to the user prompt.
        """

        payload = {
            "anthropic_version": "bedrock-2023-05-31",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 2000,
            "temperature": 0.5
        }
        model_id = "arn:aws:bedrock:eu-central-1:026090555316:inference-profile/eu.anthropic.claude-sonnet-4-20250514-v1:0"
        model_id2 = "arn:aws:bedrock:eu-central-1:026090555316:inference-profile/eu.anthropic.claude-3-7-sonnet-20250219-v1:0"
        if model_version == 3:
            model_id = model_id2

        response = self.bedrock.invoke_model(
            modelId=model_id,
            body=json.dumps(payload),
            contentType="application/json"
        )

        body = json.loads(response["body"].read())
        return body["content"][0]["text"].strip()
    

    def get_entities_ids(self, entities: List[str]):
        ids = []
        for entity in entities:
            e_url = f"{self.qloo_url}search?query={quote(entity)}"
            response = requests.get(e_url, headers=self.qloo_headers).json()
            if len(response["results"]) > 0:
                urn = response["results"][0]["entity_id"]
                # e_types = response["results"][0]["types"]
                
                ids.append(urn)
        
        return ids
    
    def get_tags_ids(self, tags: List[str], interest_type: str, user_prompt: str):
        ids = []
        for tag in tags:
            e_url = f"{self.qloo_url}v2/tags?filter.query={quote(tag)}&filter.parents.types=urn:entity:{interest_type.lower()}"
            response = requests.get(e_url, headers=self.qloo_headers).json()
            if "tags" in response["results"] and len(response["results"]["tags"]) > 0:
                # tag_id = self.extract_tag_id(tag, user_prompt, tags)                
                tag_id = response["results"]["tags"][0]["id"]             
                ids.append(tag_id)
        
        return ids
    
    def extract_parameters_from_prompt(self, prompt: str, param_schema: dict) -> dict:
        system_prompt = f"""
            You are an API assistant.

            Your task is to extract values for the following parameters from a user's natural language request. 
            Only extract parameters that are explicitly mentioned in the request.

            Return a JSON dictionary containing only the present parameters and their corresponding values.

            Here are the valid parameters:

            {json.dumps(list(param_schema.keys()), indent=2)}

            Example:
            If the user says:
            "recommendations for restaurants similar to Balthazar in NYC"

            You should return:
            {{
            "filter.location.query": ["New York City"],
            "signal.interests.entities": ["Balthazar"]
            }}

            Important:
            - Return only the dictionary.
            - Do not include any explanatory text, prefixes, or suffixes.
            - Your response will be parsed directly as JSON.

            Here is the user's request:
            "{prompt}"
        """


        response = self.call_claude(
            prompt=system_prompt
        )
        print(type(response))
        print(response)
        return json.loads(response)
    
    def mock_qloo_api_call(self, params: dict, interest_type: str) -> dict:
        """
        Placeholder for Qloo API integration. Takes interests and returns a mock result.
        Replace this with your actual Qloo API call using requests or httpx.
        """
        i_url = f"{self.qloo_url}v2/insights/?filter.type=urn:entity:{interest_type.lower()}"
        for param, val in params.items():
            if isinstance(val, list):
                for item in val:
                    
                    i_url = f"{i_url}&{param}={quote(item)}"
            else:
                i_url = f"{i_url}&{param}={quote(item)}"

        
        print(i_url)
        response = requests.get(i_url, headers=self.qloo_headers)
        print(len(response.text))
        response = response.json()  
        return response

    def serialize_qloo_response(self, qloo_response: dict):
        results = []
        for entity in qloo_response["results"]["entities"]:
            new_entity = {
                "name": entity["name"],
                "properties": entity["properties"]
            }
            results.append(new_entity)
        
        return {"results": results}
    
    def generate_final_response(self, user_prompt: str, qloo_data: dict) -> str:
        """
        Uses Claude again to synthesize a final response combining the user's request and Qloo results.
        """
        print(len(f"{qloo_data}\n\n".split()))
        final_prompt = f"""
            The user asked: "{user_prompt}"

            Here are insights from Qloo:
            {qloo_data}

            Your task:
            - Use only the insights above to generate a compelling and helpful response to the user's query.
            - Do not use general knowledge or external information — the insights are already sorted by relevance.
            - Do not mention "insights", "Qloo", or anything about data sources.
            - Format your response in **Markdown** to enhance readability.
            - Include images as **embedded images** using Markdown - not just as plain links. From the related image URLs within the insights.
            - Keep your tone natural, warm, and informative — like an expert offering thoughtful recommendations.
        """




        return self.call_claude(final_prompt)
    
    def recommend(self, prompt: str, interest_type: str):

        try:
            start_time = time.perf_counter()
            print("Extracting Params")
            params = self.extract_parameters_from_prompt(prompt, types_parameters.PARAMETERS)
            
            if "signal.interests.entities" in params:
                entities_ids = self.get_entities_ids(params["signal.interests.entities"])
                params["signal.interests.entities"] = entities_ids
            
            if "filter.tags" in params:
                tags_ids = self.get_tags_ids(params["filter.tags"], interest_type, prompt)
                params["filter.tags"] = tags_ids

            print(params)


            print("Calling Qloo API ...")
            qloo_result = self.mock_qloo_api_call(params, interest_type)
            
            serialized_results = self.serialize_qloo_response(qloo_result)

            print("\nGenerating final response...")
            final_response = self.generate_final_response(prompt, serialized_results)
            end_time = time.perf_counter()
            print(f"Execution Time: {end_time - start_time} seconds")
            return final_response
        except Exception as e:
            print(e)
            return "Can't generate suggestions at the moment!"

