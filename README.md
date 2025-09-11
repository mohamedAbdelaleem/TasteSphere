# TasteSphere Backend

TasteSphere is an intelligent recommendation engine that helps users explore personalized suggestions across categories like movies, places, podcasts, and more.

This backend is built with **Python + Django** and integrates with **Claude 4 Sonnet (via AWS Bedrock)** and **Qloo APIs** to extract meaningful insights and generate tailored responses.

---

## 🔧 How It Works

1. **User Prompt**  
   A user enters a natural-language request (e.g., "restaurants in NYC that offer brunch, vegan options, and are wheelchair accessible").

2. **Prompt Parsing**  
   Claude 4 Sonnet analyzes the prompt to extract relevant parameters like location, tags, and entities.

3. **Entity & Tag Resolution**  
   Qloo APIs are used to convert those parameters into actionable IDs for discovery.

4. **Final API Call**  
   The backend calls Qloo’s discovery endpoint with the selected interest type and parameters.

5. **Response Generation**  
   Claude 4 Sonnet uses the Qloo data to generate a compelling, personalized reply.

---

## 🛠 Tech Stack

- **Python**
- **Django**
- **AWS Bedrock (Claude 4 Sonnet)**
- **Qloo API**
