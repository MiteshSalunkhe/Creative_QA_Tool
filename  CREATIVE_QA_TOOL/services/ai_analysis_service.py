def build_analysis_prompt():

    return """
Compare the Design Image with the Website Screenshot.

Identify:

1. Missing elements
2. Missing text
3. Layout differences
4. Alignment issues
5. Color differences
6. Font differences
7. Resolution problems

Return JSON only:

{
  "issues":[
    {
      "severity":"Critical",
      "type":"Missing CTA",
      "description":"Get Started button missing"
    }
  ]
}
"""