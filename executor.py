import re
import traceback
import pandas as pd
import plotly.express as px
from sarvam_client import ask_llm

def extract_code(text: str) -> str:
    match = re.search(r"```python\s*(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()

def run_self_healing_code(df: pd.DataFrame, user_command: str, max_retries: int = 3):
    schema = f"Columns: {list(df.columns)}\nSample rows:\n{df.head(3).to_string()}"
    system_prompt = f"""
    You are an expert Python Data Analyst. You have a pandas DataFrame named `df` already loaded.
    {schema}
    Write clean Python code using `df` and `plotly.express` (as `px`) to answer the user's request.
    - Store any plotly figure in a variable named `fig` (if a chart makes sense).
    - Store a short summary sentence (in simple Bengali) in a variable named `summary_bn`.
    - Return ONLY the Python code inside ```python ... ``` blocks.
    """
    
    prompt = f"User request: {user_command}"
    logs = []

    for attempt in range(1, max_retries + 1):
        code_response = ask_llm(system_prompt, prompt)
        code = extract_code(code_response)
        logs.append(f"--- Attempt {attempt} Code ---\n{code}\n")

        local_vars = {"df": df.copy(), "pd": pd, "px": px, "fig": None, "summary_bn": ""}
        try:
            exec(code, {}, local_vars)
            logs.append(f"Attempt {attempt}: SUCCESS")
            return code, local_vars.get("fig"), local_vars.get("summary_bn", "কাজ সম্পন্ন হয়েছে।"), "\n".join(logs)
        except Exception as e:
            err = traceback.format_exc()
            logs.append(f"Attempt {attempt} ERROR:\n{err}\nFixing automatically...")
            prompt = f"The previous code failed with this error:\n{err}\n\nPrevious code:\n{code}\n\nFix the code and try again."

    return code, None, "কোড রান করতে সমস্যা হয়েছে, দয়া করে লগ দেখুন।", "\n".join(logs)