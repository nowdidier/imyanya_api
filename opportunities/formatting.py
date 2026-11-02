import requests
from django.conf import settings
from django.utils.html import escape, linebreaks

from .collectors.base import excerpt, strip_html


def _ai_prompt(opportunity):
    return (
        "Rewrite the opportunity below into a concise, neutral summary for a "
        "Rwandan opportunities website. Use only the facts provided. Do not "
        "invent duties, requirements, salaries, dates, or benefits. Return "
        "plain text only, with short paragraphs.\n\n"
        f"Title: {opportunity.title}\n"
        f"Organization: {opportunity.organization}\n"
        f"Type: {opportunity.get_kind_display()}\n"
        f"Location: {opportunity.location or 'Rwanda'}\n"
        f"Deadline: {opportunity.deadline.isoformat() if opportunity.deadline else 'not stated'}\n"
        f"Description:\n{strip_html(opportunity.description)[:6000]}\n"
    )


def _format_with_ai(opportunity):
    provider = getattr(settings, "OPPORTUNITY_AI_PROVIDER", "none").lower()
    if provider in ("", "none", "disabled"):
        return None

    model = getattr(settings, "OPPORTUNITY_AI_MODEL", "")
    prompt = _ai_prompt(opportunity)

    try:
        if provider == "openai":
            api_key = getattr(settings, "OPENAI_API_KEY", "")
            if not api_key:
                return None
            base_url = getattr(
                settings, "OPENAI_BASE_URL", "https://api.openai.com/v1"
            ).rstrip("/")
            response = requests.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model or "gpt-4o-mini",
                    "temperature": 0.2,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You summarize only facts provided by the user.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                },
                timeout=45,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return content.strip() or None

        if provider == "ollama":
            base_url = getattr(
                settings, "OLLAMA_BASE_URL", "http://localhost:11434"
            ).rstrip("/")
            response = requests.post(
                f"{base_url}/api/generate",
                json={
                    "model": model or "llama3.1",
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.2},
                },
                timeout=90,
            )
            response.raise_for_status()
            content = response.json().get("response", "")
            return content.strip() or None
    except Exception:
        return None

    return None


def format_opportunity(opportunity, source):
    max_chars = getattr(settings, "OPPORTUNITY_MAX_DESCRIPTION_CHARS", 2500)
    ai_text = _format_with_ai(opportunity)
    ai_used = bool(ai_text)

    summary = ai_text or excerpt(opportunity.description, max_chars)
    kind_label = opportunity.get_kind_display()
    location = opportunity.location or "Rwanda"
    deadline = (
        opportunity.deadline.strftime("%d %B %Y")
        if opportunity.deadline
        else "See original advert"
    )

    facts = [
        f"<li><strong>Organization:</strong> {escape(opportunity.organization)}</li>",
        f"<li><strong>Type:</strong> {escape(kind_label)}</li>",
        f"<li><strong>Location:</strong> {escape(location)}</li>",
        f"<li><strong>Deadline:</strong> {escape(deadline)}</li>",
    ]
    if opportunity.quantity > 1:
        facts.append(
            f"<li><strong>Positions:</strong> {opportunity.quantity}</li>"
        )

    apply_url = escape(opportunity.apply_url)
    source_url = escape(opportunity.source_url)
    source_name = escape(source.name)

    description_html = "\n".join(
        [
            "<h3>Opportunity summary</h3>",
            linebreaks(summary),
            "<h3>Key details</h3>",
            "<ul>",
            *facts,
            "</ul>",
            "<h3>How to apply</h3>",
            (
                f'<p>Apply through the official link: '
                f'<a href="{apply_url}" target="_blank" rel="noopener noreferrer">'
                f"{apply_url}</a></p>"
            ),
            "<hr>",
            (
                f'<p><em>Source: <a href="{source_url}" target="_blank" '
                f'rel="noopener noreferrer">{source_name}</a>. '
                "Imyanya aggregates publicly advertised opportunities. "
                "Always verify the details and deadline on the original advert "
                "before applying.</em></p>"
            ),
        ]
    )

    requirements_html = (
        linebreaks(excerpt(opportunity.requirements, 3000))
        if opportunity.requirements
        else (
            "<p>See the original advert for the full requirements and "
            "application instructions.</p>"
        )
    )

    return {
        "description": description_html,
        "requirements": requirements_html,
        "benefits": (
            "<p>See the original advert for details about benefits, salary, "
            "and working conditions.</p>"
        ),
        "ai_used": ai_used,
    }
