"""
LiveKit Voice Agent -  GTM - Go To Market Strategy  
===================================================
Voice agent for GTM that greets users, provides product information,
and captures leads in structured JSON format.
"""

import os, json
from datetime import datetime

# Env loading: absolute .env path (works regardless of CWD)  
from dotenv import load_dotenv
SCRIPT_DIR = os.path.dirname(__file__)
ENV_PATH = os.path.join(SCRIPT_DIR, ".env")
load_dotenv(ENV_PATH)

 
OPENAI_KEY = (os.getenv("OPENAI_API_KEY") or "").strip()
print(f"[env] loaded from: {ENV_PATH}")
print(f"[env] OPENAI key prefix: {OPENAI_KEY[:12]!r} len: {len(OPENAI_KEY)}")
if not (OPENAI_KEY.startswith("sk-") and len(OPENAI_KEY) > 60):
    raise RuntimeError("OPENAI_API_KEY missing/invalid. Check .env formatting (no quotes/newlines).")

# kill overrides that can break auth
for v in ("OPENAI_API_BASE", "OPENAI_ORG_ID", "OPENAI_PROJECT"):
    if os.getenv(v):
        print(f"[warn] Unsetting {v} to avoid auth/header issues")
        os.environ.pop(v, None)

# Sanity probe directly against OpenAI (before LiveKit) 
try:
    from openai import OpenAI
    _client = OpenAI(api_key=OPENAI_KEY)
    _ = _client.models.list()  # cheap call; will raise if 401
    print("[probe] OpenAI key works: models.list() succeeded")
except Exception as e:
    raise RuntimeError(f"[probe] OpenAI rejected the key: {e!r}. Rotate a fresh key and update .env.") from e

#LiveKit imports (alias the plugin to avoid name confusion)  
from livekit import agents
from livekit.agents import Agent, AgentSession, RunContext
from livekit.agents.llm import function_tool
from livekit.plugins import openai as lk_openai
from livekit.plugins import silero

# Models  
LLM_MODEL = os.getenv("LLM_CHOICE", "gpt-4o-mini")
STT_MODEL = os.getenv("STT_MODEL", "whisper-1")            
TTS_MODEL = os.getenv("TTS_MODEL", "gpt-4o-mini-tts")
TTS_VOICE = os.getenv("TTS_VOICE", "alloy")

class PlayClayAssistant(Agent):
    """PlayClay CRM voice assistant for lead generation."""
    def __init__(self):
        super().__init__(
            instructions="""You are a helpful and professional voice assistant for PlayClay.
PlayClay is a quoting tool for Manufacturers, Independent Reps, and Distributors.

Key features:
- Web-based Excel quoting app
- Minimal clicks to create/send quotes
- Scales from simple to complex quotes
- Syncs opportunity data into manufacturers' CRM
- Lead capture & nurturing
- 60-day free trial (standard), 30-day (small business)

Contact:
- Sales: contact@playclay.io
- Tech Support (24/7): support@focalcxm.freshdesk.com
- US: 4229 Lafayette Center Dr, Chantilly, VA 20151
- India: THE PLATINA, Gachibowli, Hyderabad 500032

Your role:
1) Greet and ask how to help
2) Provide info on features, pricing, trials
3) Capture lead info when interested (use capture_lead)
Keep responses natural and conversational."""
        )
        self.leads = []

    @function_tool
    async def get_current_date_and_time(self, context: RunContext) -> str:
        return datetime.now().strftime("The current date and time is %B %d, %Y at %I:%M %p")

    @function_tool
    async def get_product_info(self, context: RunContext, topic: str = "general") -> str:
        t = (topic or "general").lower()
        if t == "features":
            return ("PlayClay Features:\n"
                    "• Web-based Excel quoting\n• Minimal-click quote flow\n• Handles simple→complex quotes\n"
                    "• CRM sync to manufacturers\n• Lead capture/nurture\n• Multi-manufacturer pricelist mgmt\n"
                    "• Team planning tools\n• Affordable pricing")
        if t == "pricing":
            return ("Pricing:\n• Subscription/perpetual/custom options\n"
                    "• Free trials: 60-day (standard), 30-day (small business)\n"
                    "• Contact: contact@playclay.io")
        if t == "trial":
            return ("Trials:\n• 60-day standard (no CC), 30-day small business\n"
                    "• Start via playclay.io or contact@playclay.io")
        if t == "support":
            return ("Support:\n• 24/7: support@focalcxm.freshdesk.com\n"
                    "• Training/onboarding, customization, demos available")
        if t == "contact":
            return ("Contact:\n• Sales: contact@playclay.io\n• Support: support@focalcxm.freshdesk.com (24/7)\n"
                    "• US: 4229 Lafayette Center Dr, Chantilly, VA 20151\n• India: THE PLATINA, Gachibowli, Hyderabad 500032")
        return ("PlayClay Overview:\n• Built for Manufacturers' Reps & Distributors\n"
                "• Simplifies quoting, manages multi-manufacturer pricelists\n"
                "• CRM sync, lead capture, free trials available")

    @function_tool
    async def capture_lead(
        self, context: RunContext, customer_name: str,
        company_name: str = "", phone_number: str = "", email: str = "",
        inquiry_details: str = "", preferred_contact: str = "email"
    ) -> str:
        parts = []
        if customer_name: parts.append(f"Name: {customer_name}")
        if company_name: parts.append(f"Company: {company_name}")
        if phone_number: parts.append(f"Phone: {phone_number}")
        if email: parts.append(f"Email: {email}")
        if inquiry_details: parts.append(f"Inquiry: {inquiry_details}")
        if preferred_contact: parts.append(f"Preferred contact: {preferred_contact}")
        unstructured = " | ".join(parts)

        lead = {
            "body": {
                "org_id": "5eafefe31d552e0008e66584",
                "created_by_id": "2208",
                "owner_name": "PlayClay Voice Agent",
                "owner_emailId": "contact@playclay.io",
                "owner_username": "playclay.voiceagent",
                "customer_id": str(len(self.leads) + 1000),
                "user_id": "2208",
                "username": customer_name.split()[0] if customer_name else "Unknown",
                "user_unstructured_data": unstructured
            }
        }
        self.leads.append(lead)
        try:
            with open(os.path.join(SCRIPT_DIR, "playclay_leads.json"), "a") as f:
                json.dump(lead, f); f.write("\n")
        except Exception as e:
            print(f"[warn] Could not save lead: {e}")

        resp = [f"✓ Lead captured",
                f"Lead ID: {lead['body']['customer_id']}",
                f"Name: {customer_name}"]
        if company_name: resp.append(f"Company: {company_name}")
        if email: resp.append(f"Email: {email}")
        if phone_number: resp.append(f"Phone: {phone_number}")
        return "\n".join(resp) + "\n\nOur team will reach out shortly. Thanks!"

    @function_tool
    async def request_demo(self, context: RunContext, customer_name: str, email: str,
                           company_name: str = "", phone_number: str = "") -> str:
        result = await self.capture_lead(
            context=context,
            customer_name=customer_name,
            company_name=company_name,
            phone_number=phone_number,
            email=email,
            inquiry_details=f"Requested demo. Company: {company_name or 'N/A'}",
            preferred_contact="email"
        )
        return f"Demo request received!\n\n{result}\nYou can also request via playclay.io or contact@playclay.io."

# ---------- Worker entrypoint ----------
async def entrypoint(ctx: agents.JobContext):
    # Build nodes with explicit api_key for each
    stt = lk_openai.STT(model=STT_MODEL, api_key=OPENAI_KEY)
    llm = lk_openai.LLM(model=LLM_MODEL, api_key=OPENAI_KEY)
    tts = lk_openai.TTS(model=TTS_MODEL, voice=TTS_VOICE, api_key=OPENAI_KEY)

    session = AgentSession(stt=stt, llm=llm, tts=tts, vad=silero.VAD.load())
    await session.start(room=ctx.room, agent=PlayClayAssistant())

    await session.generate_reply(
        instructions=("Greet the user warmly as the PlayClay voice assistant and ask how you can help today. "
                      "Keep it natural and conversational.")
    )

if __name__ == "__main__":
    # Start worker (dev mode watches and hot-reloads)
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))

