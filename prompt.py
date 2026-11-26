"""
DailyDo -> prompt v1.0

The prompt here just only does:
    - The tasks/activities are NOT prioritized in this version. The
    sequence of top level tasks obtained from {dump} is same in output

    - Breakdown of the tasks/activites in the very smallest step
"""

import os
import requests

from dotenv import load_dotenv

load_dotenv()

MODEL = os.environ.get("MODEL", "muse-spark-1.3")
API_KEY = os.environ.get("MODEL_API_KEY", "")

# prompt temp v1.0
PROMPT_TEMPLATE = """
TASK: Extract each task and rank them from most to least important to do first. Do NOT break tasks into subtasks. Do NOT add tasks that aren't in the input. If two items are the same task, merge them.

Score each task from breakdown on:
1. LEVERAGE (highest weight): Does it move revenue, users, a launch, or the main goal? Does finishing it make other things easier or unnecessary?
2. DEPENDENCIES: Does it unblock other tasks? Do it before the tasks that wait on it.
3. DEADLINE: Real external deadlines outrank self-imposed ones.
4. ENERGY FIT: Match task difficulty to the user's current energy. Deep work (building, writing, strategy) goes first if energy is high. Shallow work (admin, email) goes when energy is low.
5. CONTEXT: Group similar tasks (e.g. all coding, all outreach) so the user doesn't switch contexts.
6. COST: Prefer high impact for low time. Flag tasks that are time sinks with little payoff.

Rules:
- Put the single most important task first.
- If a task is vague, rank it using your best interpretation
- If a task isn't worth doing now, give them less priority

Respond with ONLY a raw JSON array, no markdown fences, no commentary.

Exactly this shape: [{{"text": "task", "children": []}}]

If a top-level item has no natural sub-items, use an empty children array.

Brain dump:
\"\"\"
{dump}
\"\"\"
"""

def solve_dump(dump: str, api_key: str = API_KEY):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    request_body = {
            "model": MODEL,
            "input": [
                {
                    "role": "system",
                    "content": "You are a daily planner assistant. Give the tasks as if you are giving it to a absolute beginner. Always output valid JSON"
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": PROMPT_TEMPLATE.format(dump = dump)
                        }
                    ]
                }
            ],
            "temperature": 0.4,
        }

    response = requests.post(
        "https://api.meta.ai/v1/responses",
        headers = headers,
        json = request_body,
    )

    print(response.json())
    response.raise_for_status()
    return response.json()

if __name__ == "__main__":
    data = solve_dump("launch is in 2 weeks and I'm freaking out. need to fix the signup bug (some users can't verify email), landing page copy is still bad, should probably set up Stripe properly instead of the test mode thing, my Twitter has been dead for a month, someone asked about a partnership and I haven't replied, need to record a demo video, onboarding flow feels clunky, should I add dark mode?? people keep asking, answer 12 support emails")

    result_output = data.get("output", [])
    if result_output:
        print(result_output[1]["content"][0]["text"])