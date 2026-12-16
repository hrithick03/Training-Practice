# =====================================================
# 11. TOOL REGISTRY
# =====================================================

TOOLS = {
    "rag_search": rag_search,
    "calculator": calculator,
    "weather": weather,
    "date_time": date_time,
    "text_analyzer": text_analyzer,
    "general": general_llm
}


# =====================================================
# 12. LLM JSON RESPONSE
# =====================================================

def call_llm_json(prompt):

    response = ollama.chat(
        model=LLM_MODEL,
        format="json",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return json.loads(
        response["message"]["content"]
    )


# =====================================================
# 13. AUTONOMOUS PLANNER
# =====================================================

def create_plan(question):

    prompt = f"""
You are an AI agent planner.

Available tools:
{list(TOOLS.keys())}

Break the user question into the required steps.

Rules:
- Use rag_search for document questions.
- Use calculator for calculations.
- Use weather for weather.
- Use date_time for date and time.
- Use text_analyzer for text analysis.
- Use general for educational questions.
- Use multiple tools when necessary.
- Do not create unnecessary steps.
- Preserve the original question in tool inputs.

Return JSON only:

{{
    "steps": [
        {{
            "tool": "rag_search",
            "input": "What is RAG?"
        }}
    ]
}}

User question: {question}
"""

    return call_llm_json(prompt)


# =====================================================
# 14. TOOL EXECUTION
# =====================================================

def execute_tool(tool_name, tool_input):

    if tool_name not in TOOLS:
        return "ERROR: Invalid tool."

    try:

        print("\nExecuting:", tool_name)

        result = TOOLS[tool_name](tool_input)

        print("Tool Result:", result)

        return str(result)

    except Exception as e:

        return f"ERROR: {str(e)}"


# =====================================================
# 15. RESULT EVALUATION
# =====================================================

def evaluate_result(question, history):

    prompt = f"""
You are an AI agent evaluator.

Original question:
{question}

Execution history:
{json.dumps(history)}

Check whether all parts of the question
have been successfully completed.

Return JSON only.

Possible statuses:
complete
continue
retry

Rules:
- complete: All tasks are completed.
- continue: Another tool is required.
- retry: A failed tool needs another attempt.
- Never invent information.
- Do not repeat successful steps.
- Retry only with a corrected or improved input.

JSON format:

{{
    "status": "complete",
    "reason": "All tasks completed",
    "next_steps": []
}}
"""

    return call_llm_json(prompt)


# =====================================================
# 16. FINAL ANSWER
# =====================================================

def generate_final_answer(question, history):

    prompt = f"""
Answer the user's original question.

Question:
{question}

Actual tool results:
{json.dumps(history)}

Rules:
- Use actual tool results.
- Answer all parts.
- Do not invent information.
- Mention unavailable information clearly.

Generate a helpful final answer.
"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response["message"]["content"]


# =====================================================
# 17. ADVANCED AUTONOMOUS RAG AGENT
# =====================================================

def rag_agent(question):

    history = []

    MAX_STEPS = 6
    MAX_RETRIES = 2

    retry_count = 0
    step_count = 0

    # STEP 1: PLANNING

    print("\nCreating execution plan...")

    try:

        plan = create_plan(question)

        pending_steps = plan.get("steps", [])

    except Exception as e:

        return f"Planning error: {e}"

    if not pending_steps:

        return "No execution plan created."

    print("\nInitial Plan:")

    for step in pending_steps:

        print(
            step.get("tool"),
            "->",
            step.get("input")
        )

    # STEP 2: AUTONOMOUS EXECUTION LOOP

    while pending_steps and step_count < MAX_STEPS:

        current_step = pending_steps.pop(0)

        tool_name = current_step.get("tool", "")
        tool_input = current_step.get("input", "")

        if (
            tool_name not in TOOLS
            or not isinstance(tool_input, str)
        ):
            print("Invalid step. Skipping.")
            continue

        step_count += 1

        print(f"\nSTEP {step_count}")

        # STEP 3: EXECUTE TOOL

        result = execute_tool(
            tool_name,
            tool_input
        )

        history.append({
            "step": step_count,
            "tool": tool_name,
            "input": tool_input,
            "result": result
        })

        # STEP 4: EVALUATE RESULT

        print("\nEvaluating result...")

        try:

            evaluation = evaluate_result(
                question,
                history
            )

        except Exception as e:

            return f"Evaluation error: {e}"

        status = evaluation.get(
            "status", ""
        ).lower()

        print("Evaluation:", status)

        print(
            "Reason:",
            evaluation.get("reason", "")
        )

        # STEP 5: COMPLETION CHECK

        if status == "complete":

            print("\nAll tasks completed.")

            return generate_final_answer(
                question,
                history
            )

        # STEP 6: RETRY MANAGEMENT

        if status == "retry":

            if retry_count >= MAX_RETRIES:

                print("Maximum retries reached.")

                break

            retry_count += 1

            print("Retry:", retry_count)

        elif status != "continue":

            print("Invalid evaluation status.")

            break

        # STEP 7: NEW EXECUTION STEPS

        next_steps = evaluation.get(
            "next_steps", []
        )

        valid_steps = []

        for step in next_steps:

            if not isinstance(step, dict):
                continue

            name = step.get("tool")
            value = step.get("input")

            if (
                name in TOOLS
                and isinstance(value, str)
            ):

                valid_steps.append({
                    "tool": name,
                    "input": value
                })

        if not valid_steps:

            print("No additional steps available.")

            break

        pending_steps = valid_steps + pending_steps

    # STEP 8: FINAL RESPONSE

    if history:

        print("\nGenerating partial/final answer.")

        return generate_final_answer(
            question,
            history
        )

    return "Unable to complete the request."