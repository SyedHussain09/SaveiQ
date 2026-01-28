from typing import Dict, List

class ScriptTemplates:
    """
    Huge repository of proven viral script structures.
    """
    
    @staticmethod
    def get_categories() -> List[str]:
        return [
            "Tech Review", 
            "Educational/Tutorial", 
            "Vlog/Storytime", 
            "Business/Finance", 
            "Shorts/Reels (Viral Hook)",
            "Podcast Intro",
            "SaaS Product Launch"
        ]

    @staticmethod
    def get_template(category: str, topic: str) -> str:
        """Returns a filled template based on category."""
        
        if category == "Tech Review":
            return f"""
# Video Script: {topic} Review
**Format**: Tech Review (8-10 mins)

## 0:00 - The Hook
"Is the {topic} actually worth the hype, or is it just another overpriced gadget? I've been using it for 2 weeks, and the answer might surprise you."
*(Visual: B-Roll of the product, fast cuts)*

## 0:45 - The Problem/Context
"We all know the struggle of [Insert Common Problem related to {topic}]. That's where this promises to change the game."

## 2:00 - Key Feature 1: Design & Build
- Discuss materials.
- Show ports/buttons.
- "It feels premium/cheap because..."

## 4:00 - Key Feature 2: Performance
- Show Real-world tests.
- "I tried running [Heavy Task] and here is what happened..."

## 6:30 - The Deal Breaker (Critical Analysis)
"However, it's not all perfect. Here are the 3 things I hated..."
1. Battery life?
2. Software bugs?
3. Price?

## 8:00 - The Verdict
"So, should you buy the {topic}?
- Buy it if: [Type A user]
- Skip it if: [Type B user]"

## 9:00 - CTA
"If you want to check the latest price, link is in description. Don't forget to sub!"
            """
            
        elif category == "Educational/Tutorial":
            return f"""
# Video Script: How to Master {topic}
**Format**: Educational Deep Dive

## 0:00 - The Promise
"By the end of this video, you will be able to [Result of {topic}] without [Common Frustration]."

## 1:00 - Step 1: The Setup
"Before we start, you need these tools..."
*(Visual: Checklist on screen)*

## 3:00 - Step 2: The Execution
"Now, let's dive into the core technique. Watch closely as I..."
*(Visual: Screen recording or close up)*

## 5:00 - Common Mistakes
"Most people fail at {topic} because they ignore this one rule..."

## 7:00 - Advanced Tip (The 'Secret Sauce')
"Here is a pro tip that experts use..."

## 8:30 - Summary & Challenge
"Now it's your turn. Go try this and comment below how it went!"
            """
            
        elif category == "Shorts/Reels (Viral Hook)":
            return f"""
# Shorts Script: {topic}
**Duration**: 55 Seconds
**Pacing**: Fast

## 0:00 - 0:03 (The Hook)
"Stop doing [Common Mistake] with {topic}!" 
*(Visual: Red X overlay)*

## 0:03 - 0:15 (The Value)
"Use this simple hack instead. It's called the [Name] method."

## 0:15 - 0:40 (The Explanation)
"Step 1: Do this.
Step 2: Do that.
Look at the difference!"
*(Visual: Split screen comparison)*

## 0:40 - 0:55 (CTA)
"Save this for later and follow for more {topic} tips!"
            """

        elif category == "SaaS Product Launch":
            return f"""
# Promo Script: Introducing {topic}
**Goal**: Conversion / Sign-ups

## 0:00 - The Pain
"Are you tired of spending hours on [Problem]? It's exhausting, right?"

## 0:20 - The Agitation
"You're losing money and time using outdated tools like [Competitor A] and [Competitor B]."

## 0:40 - The Solution ({topic})
"Meet {topic}. The all-in-one solution designed to [Value Prop]."

## 1:00 - How It Works (3 Steps)
1. Connect your account.
2. Click analyze.
3. Get results instantly.

## 1:30 - Social Proof
"Join 10,000+ creators who are already growing faster."

## 1:50 - CTA
"Try {topic} for free today. Link in bio."
            """

        return "## Select a valid category to generate a script."

templates = ScriptTemplates()
