class Prompts:
    DIAGNOSIS = """
    ROLE: Principal SRE.
    CONTEXT FROM DOCS: {context}
    ERROR LOGS:
    {logs}
    
    TASK: Identify the specific file, function, and error type causing the crash.
    OUTPUT: A concise 1-sentence diagnosis.
    """

    PATCH = """
    ROLE: Senior Python Engineer.
    DIAGNOSIS: {diagnosis}
    ERROR LOGS: {logs}
    
    TASK: Rewrite the crashing file to be robust.
    REQUIREMENTS:
    1. Fix the root cause.
    2. Add type hinting (PEP 484).
    3. Add try/except blocks with specific error handling (return 400 JSON).
    4. OUTPUT ONLY RAW PYTHON CODE. NO MARKDOWN.
    """
