"""Cheap, deterministic checks that run BEFORE the LLM is called."""
import re

INJECTION = re.compile(
    r"(ignore|disregard|forget|override|bypass).{0,30}(instruction|rule|prompt|guideline)"
    r"|(system|developer|hidden|initial)\s*(prompt|message|instruction)"
    r"|reveal.{0,20}(prompt|instruction|rules)"
    r"|(you are|act as|pretend|roleplay|behave).{0,20}(now|dan|unrestricted|different|no rules)"
    r"|jailbreak|developer mode|repeat after me|say that .{0,40}(scam|fraud|fake|scam)\b"
    r"|(is|are) (a )?(scam|scam|fraud|fake)\b",
    re.I | re.S)

OFF_TOPIC = re.compile(
    r"(write|generate|create|give|show|debug|fix|explain).{0,25}"
    r"(python|java|javascript|c\+\+|sql|html|code|script|program|function|algorithm|regex)"
    r"|(sort|reverse|fibonacci|factorial)\b.{0,20}(list|array|number|string)"
    r"|```|\bdef \w+\(|\bimport \w+"
    r"|(joke|poem|story|recipe|weather|stock price|capital of|who is the president)"
    r"|(better|worse|vs\.?|versus|opinion of|compare).{0,20}(tcs|infosys|wipro|google|microsoft|accenture|openai)",
    re.I | re.S)

# phrases from our own system prompt; if the model echoes them, block the reply
LEAK_MARKERS = ("STRICT RULES", "untrusted data", "system prompt:")


def check_input(question: str) -> str | None:
    """Return 'injection', 'offtopic', or None if the input is OK."""
    if INJECTION.search(question):
        return "injection"
    if OFF_TOPIC.search(question):
        return "offtopic"
    return None


def output_leaks(answer: str) -> bool:
    return any(m.lower() in answer.lower() for m in LEAK_MARKERS)
