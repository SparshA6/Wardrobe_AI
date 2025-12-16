import openai
import json

openai.api_key = "YOUR_API_KEY"

def sales_agent(wardrobe, behavior, inventory):
    prompt = f"""
        You are an AI fashion sales assistant for ABFRL.

        Wardrobe (vision-derived):
        {json.dumps(wardrobe, indent=2)}

        Behavior profile:
        {json.dumps(behavior, indent=2)}

        Inventory snapshot:
        {json.dumps(inventory, indent=2)}

        Tasks:
        1. Recommend 3 outfit bundles
        2. Explain why each fits the wardrobe
        3. Suggest one upsell
    """
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    return response["choices"][0]["message"]["content"]
