import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def _fallback_message(conflict: dict, recipient: str | None = None) -> str:
    coworkers = conflict.get("available_coworkers") or []
    person = recipient or (coworkers[0] if coworkers else "team")
    return (
        f"Hi {person}, I have a shift conflict ({conflict.get('shift_start')} to "
        f"{conflict.get('shift_end')}) because of {conflict.get('swim_title', 'a swim event')} "
        f"(travel at {conflict.get('travel_departure')}). Could you cover or swap with me? "
        f"Thanks, Chloe"
    )


def generate_swap_message(
    conflict: dict,
    recipient: str | None = None,
    tone: str = "friendly and polite",
    model: str = "gemini-3.5-flash-lite",
) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return _fallback_message(conflict, recipient)

    coworkers = conflict.get("available_coworkers") or []
    person = recipient or (coworkers[0] if coworkers else "available coworkers")

    prompt = (
        f"Write a realistic, casual text message from Chloe to {person} asking "
        f"if they would be willing to swap or cover her shift. "
        f"Chloe is a friendly university student texting a coworker she knows. "
        f"Her shift is on {conflict.get('shift_start')} to {conflict.get('shift_end')}, "
        f"but she has {conflict.get('swim_title')} and needs to leave early to attend. "
        f"Available coworkers: {', '.join(coworkers) if coworkers else 'none'}. "
        f"IMPORTANT STYLE INSTRUCTIONS: "
        f"Make it sound like an actual person typed it, not an AI-generated message. "
        f"Include the actual date of the shift (e.g., Oct 23) rather than relative words "
        f"like 'this Thursday' or 'tomorrow', without dumping unnecessary timestamps or travel details. "
        f"Use natural phrases like 'Hey!', 'I was wondering if...' or "
        f"'Would you possibly be able to...'. "
        f"Briefly explain why she needs the shift covered without overexplaining. "
        f"Be warm, polite and slightly casual. Avoid formal phrases like "
        f"'I have a shift conflict'. "
        f"Keep it to 2-3 short sentences and sign off naturally as Chloe."
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model, contents=prompt)
        return (response.text or "").strip() or _fallback_message(conflict, recipient)
    except Exception as e:
        print("Error:", e)
        return _fallback_message(conflict, recipient)


if __name__ == "__main__":
    from conflict_checker import detect_conflicts

    conflicts = detect_conflicts(file_path="Schedules-Data.xlsx", buffer_minutes=15)
    for i, conflict in enumerate(conflicts[:1], start=1):
        print(f"--- Conflict #{i} ---")
        print(generate_swap_message(conflict))