import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import json
from pydantic import BaseModel, Field

class BodyPartPlan(BaseModel):
    body_part:str=Field(description="Single body part name, such as legs , shoulder , bisceps etc")
    duration:int=Field(description="duration in minutes")
    excercise:list[str] = Field(description="list of excercise which are Main Workout")


env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

MODEL = os.getenv("MODEL_NAME") or os.getenv("MODEL")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "ollama")

if not MODEL:
    raise ValueError("Model not found! Check MODEL_NAME in your .env file.")

client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

TOOL={
    "type":"function",
    "function":{
        "name":"get_workout_plan",
        "description":"Get a workout plan for a given body part",
        "parameters":{
            "type":"object",
            "properties":{
                "body_part":{
                    "type":"string",
                    "description":"The body part to get the workout plan for"
                },
                # "duration":{
                #     "type":"string",
                #     "description":"The duration of the workout in minutes"
                # }
            },
            "required":["body_part"],
        }
    }
}



def get_workout_plan(body_part):
    bodypart=body_part.lower().strip()
    if bodypart == "legs":
        return "Legs workout plan for 30 minutes"
    elif bodypart == "shoulders":
        return "Shoulders workout plan for 10 minutes"
    else:
        return "Other part workout plan for 20 minutes"
    
function_map ={
    "get_workout_plan":get_workout_plan
}

MESSAGES = [
    {
        "role": "system",
        "content": (
        "Role: You are a gym trainer"
        "style:Answer in simple words and be polite."
        "Scope:You should only provide the workout and diet plan for the given body part and duration."
        "Rule:you support people in providing a workout and diet plan for different parts of the body."
        )
    },
    {
        "role": "user",
        "content": "I want to start building my body part legs and shoulders, what should I do first?",
    },
]



response = client.chat.completions.create(model=MODEL, messages=MESSAGES, tools=[TOOL])
tools_calls = response.choices[0].message.tool_calls
if tools_calls:
    for tool_call in tools_calls:
        function_name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)
        body_part = args.get("body_part")
        result = function_map[function_name](body_part)

        print(f"function name = {function_name} and argument = {args}")

        # Isolate this follow-up call to just this single tool call & result
        single_call_messages = [
            {
                "role":"system",
                "content": (
            "Role: You are a gym trainer"
            "style:Answer in simple words and be polite."
            "Scope:You should only provide the workout and diet plan for the given body part and duration."
            "Rule:you support people in providing a workout and diet plan for different parts of the body."
            )
            },
            {
                "role": "user",
                "content": f"Give me a workout plan for {body_part}.",
            },
            response.choices[0].message,
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            },
            
        ]

        step_response = client.chat.completions.parse(
            model=MODEL,
            messages=single_call_messages,
            response_format=BodyPartPlan,
        )
        print(step_response.choices[0].message.content)
        print("-" * 50)
