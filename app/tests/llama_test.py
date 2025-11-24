import json
from openai import OpenAI, APIConnectionError
from openai.types.chat import ChatCompletion


# ... (client setup code) ...

def call_local_llama_safely(model_name: str) -> dict:
    SYSTEM_PROMPT = """You are a financial backtest configuration parser. Your job is to extract parameters from natural language prompts and convert them to a structured JSON format.

        Extract the following parameters if mentioned:
        1. initial_date: The start date for the backtest (format: YYYY-MM-DD)
        2. n: Number of top securities to select (positive integer)
        3. data_field: The data field to rank securities by (e.g., market_capitalization, volume, prices, adtv_3_month)

        IMPORTANT: Respond ONLY with a valid JSON object, no other text. Use these exact keys:
        {
            "initial_date": "YYYY-MM-DD" or null if not specified,
            "n": integer or null if not specified,
            "data_field": "field_name" or null if not specified
        }

        Examples:
        - "Run a backtest starting from 2023-01-01" → {"initial_date": "2023-01-01", "n": null, "data_field": null}
        - "Run a backtest using the top 50 securities based on market_capitalization" → {"initial_date": null, "n": 50, "data_field": "market_capitalization"}
        - "Run a backtest starting from 2022-06-01 with the top 100 securities by volume" → {"initial_date": "2022-06-01", "n": 100, "data_field": "volume"}
        - "backtest top 25 by adtv" → {"initial_date": null, "n": 25, "data_field": "adtv_3_month"}
        """
    try:
        client = OpenAI(base_url="http://localhost:11434/v1", api_key="DUMMY_API_KEY")
        print("client created")

        completion: ChatCompletion = client.chat.completions.create(
            model=model_name,
            messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": "Run a backtest using 'sentiment_score' as the data field"}
                ],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        print("completion created")
        response_text = completion.choices[0].message.content.strip()
        print("response created", response_text)
        return json.loads(response_text)

    except APIConnectionError as e:
        # Handle the specific error when the server is down
        print("🚨 ERROR: Failed to connect to Ollama.")
        print("Please ensure Ollama is running at http://localhost:11434 and the model is pulled.")
        return {"error": "LLM_CONNECTION_FAILED", "detail": str(e)}

    except Exception as e:
        # Handle other potential errors (like JSON parsing or rate limiting)
        print(f"An unexpected error occurred during LLM call: {e}")
        return {"error": "UNEXPECTED_LLM_ERROR", "detail": str(e)}

if __name__ == "__main__":
    call_local_llama_safely("llama3.1:latest")