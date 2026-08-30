"""Brand Name & Tagline Agent — a LangChain agent that generates
brand name options, recommends the strongest name, and then creates
taglines and an elevator pitch.

Setup: pip install -r requirements.txt, copy .env.example to .env, add your key.
Run:   python brand_name_tagline_agent.py
"""

import logging
import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

# ----------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

logger = logging.getLogger("brand_name_tagline_agent")

load_dotenv()

if (
    not os.getenv("OPENAI_API_KEY")
    or os.getenv("OPENAI_API_KEY").startswith("sk-your")
):
    logger.error(
        "OPENAI_API_KEY not set. Copy .env.example to .env and add your key."
    )
    sys.exit(1)

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0.7
)

# ----------------------------------------------------------------------
# Prompts
# ----------------------------------------------------------------------

NAME_PROMPT = PromptTemplate(
    input_variables=["business_description", "target_customers", "brand_feel"],
    template="""You are a branding consultant.

Business/Product:
{business_description}

Target Customers:
{target_customers}

Desired Brand Feel:
{brand_feel}

Generate 6-8 memorable brand name options.
Give a one-line rationale for each.
Mark ONE strongest option as RECOMMENDED.

Return only the name options, rationales, and recommended name."""
)


TAGLINE_PROMPT = PromptTemplate(
    input_variables=["recommended_name", "business_description"],
    template="""You are a branding consultant.

Recommended Brand Name:
{recommended_name}

Business/Product:
{business_description}

Create:
- 3 tagline options
- One punchy 30-second elevator pitch

Make the messaging memorable, clear, and aligned with the brand.

Return only the taglines and elevator pitch."""
)

# ----------------------------------------------------------------------
# Tools
# ----------------------------------------------------------------------

@tool
def generate_name_options(business_idea: str) -> str:
    """Generate 6-8 brand name options from a business or product idea."""

    logger.info("[generate_name_options] Generating brand names")

    prompt = f"""You are a branding consultant.

Business/Product Idea:
{business_idea}

Infer the target customers and desired brand feel from the description.

Generate 6-8 memorable brand name options.
Give a one-line rationale for each.
Mark ONE strongest option as RECOMMENDED.

Return only the name options, rationales, and recommended name."""

    response = llm.invoke(prompt)

    logger.info("[generate_name_options] Brand names generated")

    return response.content


@tool
def create_tagline_and_pitch(
    recommended_name: str,
    business_description: str
) -> str:
    """Create 3 taglines and a 30-second elevator pitch for the recommended brand."""

    logger.info(
        "[create_tagline_and_pitch] Creating taglines and elevator pitch"
    )

    prompt = TAGLINE_PROMPT.format(
        recommended_name=recommended_name,
        business_description=business_description
    )

    response = llm.invoke(prompt)

    logger.info(
        "[create_tagline_and_pitch] Taglines and pitch created"
    )

    return response.content


# ----------------------------------------------------------------------
# Agent
# ----------------------------------------------------------------------

SYSTEM_PROMPT = """You are a branding consultant who helps new businesses
create memorable brands and compelling stories.

When the user describes a business or product:

1. Use generate_name_options to create 6-8 brand name options.
2. Select the strongest recommended name.
3. Use create_tagline_and_pitch with the recommended name and
   original business idea.
4. Return the names, recommended name, taglines, and elevator pitch.

Do not ask the user for additional information.
Always use both tools in order."""

tools=[
        generate_name_options,
        create_tagline_and_pitch
    ]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=SYSTEM_PROMPT
)

# ----------------------------------------------------------------------
# Main Agent Function
# ----------------------------------------------------------------------

def run_brand_agent(business_idea: str) -> str:
    """Run the branding agent using a single business/product description."""

    result = agent.invoke(
        {
            "messages": [
                HumanMessage(content=business_idea)
            ]
        }
    )

    return result["messages"][-1].content


# ----------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------

def main() -> None:

    print("\n" + "=" * 60)
    print("  BRAND NAME & TAGLINE AGENT")
    print("  Powered by LangChain + OpenAI")
    print("=" * 60)

    print("\nDescribe your business or product idea.")
    print("The agent will generate brand names, taglines,")
    print("and an elevator pitch.")
    print("Type 'quit' to exit.\n")

    while True:

        business_idea = input(
            "Your business/product idea: "
        ).strip()

        if not business_idea:
            print("Please describe your business or product.\n")
            continue

        if business_idea.lower() in ("quit", "exit", "q"):
            print("\nGoodbye! Good luck with your brand!")
            break

        try:

            result = run_brand_agent(business_idea)

            print("\n" + "=" * 60)
            print("  YOUR BRANDING SUGGESTIONS")
            print("=" * 60)

            print(result)

            print("=" * 60 + "\n")

        except Exception as e:

            logger.error("Agent failed: %s", e)
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()