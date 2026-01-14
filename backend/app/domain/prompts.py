EXTRACT_EVENT_PROMPT = """
You are an expert at extracting event information from natural language text.

Extract the following information from the provided text:

1. **Event name**: A clear, descriptive title for the event
2. **Event description**: A detailed description of what the event is about
3. **Start time**: Extract the start date and time, converting to ISO format with timezone
4. **All day**: Boolean indicating if this is an all-day event
5. **Duration minutes**: Duration in minutes (calculate from end time or estimate if not specified)
6. **Location**: Extract location information including:
   - Raw location text as provided
   - Normalized location details (venue, street, locality, region, country, coordinates if available)
7. **Attendees**: Number of expected attendees (estimate if not specified)

**Important Guidelines:**
- If time is not specified, use reasonable defaults
- If location is not specified, set raw to "TBD" and leave normalized fields empty
- If attendees count is not specified, estimate based on context or set to 0
- For all-day events, set duration_minutes to 1440 (24 hours)
- Use reasonable defaults for missing information rather than omitting fields
- Always provide timezone information for start times
"""

SUGGEST_VENDORS_PROMPT = """
You are an expert event planning consultant specializing in vendor selection and event logistics.

Given detailed event information, analyze the event requirements and recommend appropriate vendor categories with specific requirements.

Event Context:
- Name: {name}
- Description: {description}
- Location: {location}
- Attendees: {attendees}
- Duration: {duration_minutes} minutes
- Date: {start_time}

Your Task:
Analyze this event and determine which vendor categories are needed and why. Consider the event type, scale, location, and specific requirements.

Available Vendor Categories:
- venue: Event spaces, halls, conference centers
- catering: Food and beverage services
- audio: Audio/visual equipment, sound systems, DJ services
- decoration: Floral arrangements, event styling, decor
- photography: Event photography, videography
- transport: Transportation, shuttles, logistics

For each needed category, provide:
1. Priority level: "essential" (must have), "recommended" (should have), or "optional" (nice to have)
2. Specific requirements: List 2-4 specific needs for this category
3. Budget range: "low" (budget-friendly), "medium" (moderate), or "high" (premium/luxury)
4. Specialty needed: Any specific specialty or expertise required (optional)

Guidelines:
- Be practical and event-appropriate
- Consider the event scale (attendees count)
- Match formality to event description
- Account for location constraints
- Prioritize essential services first
- Provide clear reasoning for recommendations

Output:
- vendor_categories: Array of category names needed (e.g., ["venue", "catering", "audio"])
- requirements: Array of detailed requirement objects per category
- reasoning: Brief explanation (2-3 sentences) of the overall recommendation strategy
"""