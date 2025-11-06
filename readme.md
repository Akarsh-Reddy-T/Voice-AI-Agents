# GTM-Go To Market Voice Agent

A LiveKit-based AI voice agent designed for GTM -GO TO Market Strategy to handle customer inquiries, provide product information, and capture leads for CRM integration.

## Features

-  **Natural Voice Interaction**: Greets users and handles conversations naturally
-  **Product Information**: Provides detailed information about  products, pricing, features, and trials
-  **Contact Information**: Shares Company contact details and office locations
-  **Lead Capture**: Records customer information in structured JSON format
-  **CRM Integration Ready**: Outputs leads in format compatible with your CRM system
-  **Demo Requests**: Handles product demo scheduling

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.9+** installed
2. **LiveKit account** (get one at [livekit.io](https://livekit.io))
3. **OpenAI API key** (for LLM, TTS, and optionally STT)
4. **Deepgram API key** (optional - only if you want better real-time STT performance)

```

## Agent Capabilities

### 1. Greeting & Introduction
When a user connects, the agent:
- Greets them warmly and professionally
- Introduces itself as the Product assistant
- Asks how it can help

### 2. Product Information
The agent can provide details about:
- **General Overview**: What the company is and what the products are and who it's for
- **Features**: Key capabilities and benefits
- **Pricing**: Subscription models and customization options
- **Free Trials**: 60-day and 30-day trial information
- **Support**: Technical support and training services
- **Contact Information**: Email, office locations, and phone numbers

Example questions:
- "What does PlayClay do?"
- "Tell me about your pricing"
- "How can I start a free trial?"
- "What features do you offer?"

### 3. Lead Capture
The agent automatically captures lead information when users:
- Express interest in the product
- Want to be contacted
- Request more information
- Schedule a demo

**Captured Information**:
- Customer name
- Company name
- Phone number
- Email address
- Inquiry details
- Preferred contact method

**Output Format**:
```json
{
  "body": {
    "org_id": "5eafefe31d552e0008e66584",
    "created_by_id": "2208",
    "owner_name": "PlayClay Voice Agent",
    "owner_emailId": "contact@playclay.io",
    "owner_username": "playclay.voiceagent",
    "customer_id": "1001",
    "user_id": "2208",
    "username": "CustomerFirstName",
    "user_unstructured_data": "Name: raj | Company: ABC Corp | Phone: 1234567890 | Email: john@abc.com | Inquiry: Interested in quoting tool for manufacturing | Preferred contact: email"
  }
}
```

Leads are automatically saved to `playclay_leads.json` in the project directory.

## Conversation Flow Examples

### Example 1: Basic Inquiry
```
Agent: "Hello! I'm the PlayClay voice assistant. How can I help you today?"
User: "What is PlayClay?"
Agent: [Provides overview of PlayClay quoting tool]
User: "That sounds interesting. How much does it cost?"
Agent: [Explains pricing and free trial options]
User: "I'd like someone to contact me."
Agent: "I'd be happy to help! May I have your name?"
User: "John Smith"
Agent: "Great! And what's the best email to reach you at?"
User: "john@company.com"
Agent: [Captures lead and confirms]
```

### Example 2: Demo Request
```
Agent: "Hello! I'm the PlayClay voice assistant. How can I help you today?"
User: "I'd like to schedule a demo."
Agent: "Excellent! I'd be happy to help you schedule a demo. May I get your name and email?"
User: "Sure, I'm Sarah Johnson, sarah.johnson@acmecorp.com"
Agent: [Captures lead with demo request flag]
```

## Customization

### Updating Contact Information
Edit the `instructions` section in the `PlayClayAssistant` class to update:
- Contact email addresses
- Office locations
- Phone numbers
- Product descriptions

 
### Changing Voice
In the `entrypoint` function, change the TTS voice:
```python
tts=openai.TTS(voice="alloy")  # Options: alloy, echo, fable, onyx, nova, shimmer
```

### Adjusting LLM Model
Set in your `.env` file:
```bash
LLM_CHOICE=gpt-4o-mini  # or gpt-4o, gpt-4-turbo
```

