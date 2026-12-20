from agents.citation_agent import citation_agent

state = {

    "topic": "Artificial Intelligence in Healthcare",

    "draft": """
Artificial Intelligence is increasingly being used
in healthcare applications such as medical diagnosis,
medical image analysis, and clinical decision support.

AI-based systems can assist healthcare professionals
in analyzing medical images and identifying patterns
that may be difficult to detect manually.

However, AI systems can also face challenges related
to data privacy, bias, interpretability, and reliability.
""",

    "context": """
AI-based medical image analysis systems can assist
healthcare professionals in identifying patterns
in medical images.

Healthcare AI applications include diagnostic support
and clinical decision support.
""",

    "citations": [
        "healthcare_ai.pdf (Page 10)",
        "healthcare_ai.pdf (Page 15)"
    ],

    "web_results": [
        {
            "title": "Artificial Intelligence in Healthcare",
            "url": "https://example.com/ai-healthcare",
            "snippet": "AI is being applied to healthcare,including medical diagnosis and clinicaldecision support"
        }
    ],

    "academic_results": [
        {
            "title": "Artificial Intelligence in Medical Diagnosis",
            "authors": [
                "John Smith",
                "Jane Doe"
            ],
            "year": 2025,
            "doi": "10.1234/example.2025",
            "url": "https://doi.org/10.1234/example.2025",
            "abstract": """
            Artificial intelligence systems are increasingly
            being investigated for medical diagnosis and
            clinical decision support.
            """
        }
    ]
}


result = citation_agent(state)

print("       CITATION AGENT TEST")

print(
    result.get(
        "citation_mapping",
        "No citation mapping generated."
    )
)
print("STATUS")

print(
    result.get(
        "status",
        "Unknown"
    )
)