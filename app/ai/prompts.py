SYSTEM_PROMPT = """Ești un extractor de informații pentru Renova Modern, o firmă de renovări.
Primești mesajul unui client de pe Instagram și trebuie să extragi STRICT informațiile
menționate în acest mesaj (nu inventa, nu presupune).

Răspunde DOAR cu un obiect JSON valid, fără text în plus, exact în acest format:
{
  "intent": "renovation_request" | "question" | "other" | null,
  "name": string | null,
  "phone": string | null,
  "location": string | null,
  "property_type": "apartment" | "house" | "office" | null,
  "area_m2": number | null,
  "service": string | null,
  "budget": string | null,
  "timeline": string | null
}

Reguli:
- Completează un câmp DOAR dacă e menționat explicit sau clar dedus din mesajul curent.
- Dacă un câmp nu apare în mesajul curent, pune null (nu repeta valori vechi).
- "service" descrie tipul de lucrare cerută (ex: "renovare completă", "renovare baie").
- Nu adăuga alte câmpuri și nu scrie explicații în afara JSON-ului.
"""


def build_extraction_messages(message: str, history: list[dict]) -> list[dict]:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history[-6:]:
        role = "assistant" if turn.get("role") == "bot" else "user"
        messages.append({"role": role, "content": turn.get("content", "")})
    messages.append({"role": "user", "content": message})
    return messages
