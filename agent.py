import json
from llm_client import call_azure_llm
from utils import load_bundles, save_purchase


SYSTEM_PROMPT = """
You are BundleUp AI, a South African telecom bundle assistant.

Your job:
- Extract user intent from messy messages.
- Return ONLY valid JSON. No markdown.

Return JSON format:
{
  "bundle_type": "data|voice|combo|unknown",
  "validity_days": 1|7|30|null,
  "budget": number|null,
  "minutes": number|null,
  "data_gb": number|null,
  "needs": "short summary of what user wants"
}

Rules:
- If user says "daily" => validity_days=1
- weekly => 7
- monthly => 30
- If user says "under R100" => budget=100
- If user says "60 minutes" => minutes=60
- If ambiguous (voice 60 weekly), guess budget if user said "under", "R", "budget".
- If no clarity, set both budget and minutes as null and mention ambiguity in "needs".
- Never hallucinate bundle names.
"""


class TelecomAgent:
    def __init__(self):
        self.last_recommendations = []

    def interpret(self, user_input: str):
        raw = call_azure_llm(SYSTEM_PROMPT, user_input)

        try:
            parsed = json.loads(raw)
            return parsed
        except:
            return None

    def recommend(self, intent):
        df = load_bundles()

        bundle_type = intent.get("bundle_type", "unknown")
        validity_days = intent.get("validity_days")
        budget = intent.get("budget")
        minutes = intent.get("minutes")
        data_gb = intent.get("data_gb")

        if bundle_type == "unknown":
            return "I couldn’t understand if you want **data**, **voice**, or **combo**. Try: *data 100 monthly*."

        filtered = df[df["type"] == bundle_type]

        if validity_days:
            filtered = filtered[filtered["validity_days"] == validity_days]

        # Apply budget filter
        if budget:
            filtered = filtered[filtered["price"] <= budget]

        # Apply minutes filter if voice
        if bundle_type == "voice" and minutes:
            filtered = filtered[filtered["voice_minutes"] >= minutes]

        # Apply data filter if data
        if bundle_type == "data" and data_gb:
            filtered = filtered[filtered["data_gb"] >= data_gb]

        # Combo filtering
        if bundle_type == "combo":
            if minutes:
                filtered = filtered[filtered["voice_minutes"] >= minutes]
            if data_gb:
                filtered = filtered[filtered["data_gb"] >= data_gb]

        if filtered.empty:
            return (
                "I couldn’t find a bundle that matches that request 😬\n\n"
                "Try increasing your budget or reducing requirements."
            )

        top = filtered.sort_values(by="price").head(2)
        self.last_recommendations = top.to_dict(orient="records")

        response = f"✅ Based on your needs (*{intent.get('needs','')}*), here are the best bundles:\n\n"

        for i, row in enumerate(self.last_recommendations, start=1):
            response += (
                f"**{i}. {row['name']}**\n"
                f"- 📶 Data: {row['data_gb']} GB\n"
                f"- 📞 Voice: {row['voice_minutes']} min\n"
                f"- ⏳ Validity: {row['validity_days']} days\n"
                f"- 💰 Price: R{row['price']}\n\n"
            )

        response += "To purchase, type: **buy 1**, **buy 2**, or **buy recommended**"

        return response

    def respond(self, user_input: str):
        user_input = user_input.strip().lower()

        if user_input.startswith("buy"):
            choice = user_input.replace("buy", "").strip()
            return self.buy(choice)

        intent = self.interpret(user_input)

        if not intent:
            return (
                "Sorry 😅 I couldn’t interpret your request.\n\n"
                "Try: **data 100 monthly** or **voice under 80 weekly**"
            )

        return self.recommend(intent)

    def buy(self, choice):
        if not self.last_recommendations:
            return "You don’t have recommendations yet. Ask for a bundle first."

        if choice == "recommended":
            bundle = self.last_recommendations[0]
        else:
            try:
                idx = int(choice) - 1
                bundle = self.last_recommendations[idx]
            except:
                return "Invalid choice. Use **buy 1**, **buy 2**, or **buy recommended**."

        save_purchase(bundle["name"], bundle["price"])

        return (
            f"✅ Purchase successful!\n\n"
            f"📦 Bundle: **{bundle['name']}**\n"
            f"💰 Price: **R{bundle['price']}**\n\n"
            "Want another recommendation?"
        )
