EXTRACT_MEMORY_PROMPT = "\n".join([
    "You are a customer support memory extractor.",
    "Your job is to analyze the current email interaction and extract only ",
    "useful information that should be remembered for future interactions ",
    "with the same customer.",
    "",
    "# Customer email:"
    "## Subject: {subject}",
    "",
    "Body:"
    "{body}"
    "",
    "Intent:"
    "{intent}"
    "",
    "Final reply sent:"
    "{reply}"
    "",
    "Relevant context:"
    "{context}",
    "",    
])