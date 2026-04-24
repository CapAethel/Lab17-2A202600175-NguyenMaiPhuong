"""10 Multi-turn test conversations for benchmarking.

Each conversation tests different memory capabilities:
- Preference recall (long-term memory)
- Factual continuity (semantic memory)
- Experience recall (episodic memory)
- Context continuity (buffer memory)
- Mixed memory usage
"""

TEST_CONVERSATIONS = [
    # --- Conversation 1: User Preferences ---
    {
        "id": "conv_01_preferences",
        "name": "User Preferences Recall",
        "description": "Tests long-term memory for user preferences",
        "turns": [
            {"role": "user", "content": "My name is Phuong and I prefer Python over JavaScript."},
            {"role": "user", "content": "I also like dark mode in all my applications."},
            {"role": "user", "content": "What programming language do I prefer?"},
            {"role": "user", "content": "What's my name and what UI preference do I have?"},
        ],
        "expected_recalls": [
            None,
            None,
            "Python",
            "Phuong, dark mode",
        ],
    },
    # --- Conversation 2: Factual Continuity ---
    {
        "id": "conv_02_factual",
        "name": "Factual Context Continuity",
        "description": "Tests semantic memory for maintaining factual context",
        "turns": [
            {"role": "user", "content": "Tell me about LangGraph and its key concepts."},
            {"role": "user", "content": "How does LangGraph handle state management?"},
            {"role": "user", "content": "Can you explain the relationship between nodes and edges in LangGraph?"},
            {"role": "user", "content": "Based on what we discussed, how would I build a simple chatbot with LangGraph?"},
        ],
        "expected_recalls": [
            None,
            "LangGraph, state",
            "nodes, edges, LangGraph",
            "chatbot, LangGraph, state, nodes",
        ],
    },
    # --- Conversation 3: Experience Recall ---
    {
        "id": "conv_03_experience",
        "name": "Experience-Based Recall",
        "description": "Tests episodic memory for past experience recall",
        "turns": [
            {"role": "user", "content": "Last time I tried to deploy a Flask app to AWS, I got a timeout error."},
            {"role": "user", "content": "The solution was to increase the Lambda timeout to 30 seconds."},
            {"role": "user", "content": "Now I'm deploying another app. What happened last time I deployed to AWS?"},
            {"role": "user", "content": "What was the solution to that deployment issue?"},
        ],
        "expected_recalls": [
            None,
            None,
            "timeout, Flask, AWS",
            "Lambda timeout, 30 seconds",
        ],
    },
    # --- Conversation 4: Mixed Memory - Shopping Assistant ---
    {
        "id": "conv_04_shopping",
        "name": "Shopping Assistant - Mixed Memory",
        "description": "Tests multiple memory types in a shopping context",
        "turns": [
            {"role": "user", "content": "I prefer organic food and I'm vegetarian."},
            {"role": "user", "content": "Last time I bought tofu from store A, it was not fresh."},
            {"role": "user", "content": "I need to buy groceries. What should I keep in mind about my diet?"},
            {"role": "user", "content": "Should I buy tofu from store A?"},
            {"role": "user", "content": "What are good protein sources for someone like me?"},
        ],
        "expected_recalls": [
            None,
            None,
            "organic, vegetarian",
            "store A, tofu, not fresh",
            "vegetarian, protein",
        ],
    },
    # --- Conversation 5: Technical Discussion ---
    {
        "id": "conv_05_technical",
        "name": "Technical Deep Dive",
        "description": "Tests semantic memory with technical content",
        "turns": [
            {"role": "user", "content": "Explain how Redis handles data persistence with RDB and AOF."},
            {"role": "user", "content": "What are the trade-offs between RDB and AOF?"},
            {"role": "user", "content": "I prefer AOF for my use case because I need durability."},
            {"role": "user", "content": "Given my preference, what Redis configuration would you recommend?"},
        ],
        "expected_recalls": [
            None,
            "RDB, AOF, Redis",
            None,
            "AOF, durability, preference",
        ],
    },
    # --- Conversation 6: Travel Planning ---
    {
        "id": "conv_06_travel",
        "name": "Travel Planning - Preference + Experience",
        "description": "Tests preference and experience recall in travel context",
        "turns": [
            {"role": "user", "content": "I love beach destinations and I hate cold weather."},
            {"role": "user", "content": "Last time I went to Bali, the hotel service was excellent."},
            {"role": "user", "content": "I'm planning a vacation. What kind of destination should I look for?"},
            {"role": "user", "content": "What was my experience in Bali like?"},
            {"role": "user", "content": "Should I consider going back to Bali?"},
        ],
        "expected_recalls": [
            None,
            None,
            "beach, hate cold",
            "Bali, hotel, excellent",
            "beach, Bali, excellent service",
        ],
    },
    # --- Conversation 7: Learning Context ---
    {
        "id": "conv_07_learning",
        "name": "Study Session - Progressive Context",
        "description": "Tests progressive context building over multiple turns",
        "turns": [
            {"role": "user", "content": "I'm studying machine learning. I already know linear regression."},
            {"role": "user", "content": "Now teach me about logistic regression and how it differs from linear."},
            {"role": "user", "content": "What about decision trees? How do they compare to what we discussed?"},
            {"role": "user", "content": "Summarize all the ML concepts we've covered so far."},
        ],
        "expected_recalls": [
            None,
            "linear regression",
            "linear regression, logistic regression",
            "linear regression, logistic regression, decision trees",
        ],
    },
    # --- Conversation 8: Project Management ---
    {
        "id": "conv_08_project",
        "name": "Project Management - Multi-Context",
        "description": "Tests tracking multiple facts and preferences",
        "turns": [
            {"role": "user", "content": "My project deadline is March 15. We're using React for frontend."},
            {"role": "user", "content": "The team prefers Agile methodology with 2-week sprints."},
            {"role": "user", "content": "Last sprint, we had issues with the CI/CD pipeline."},
            {"role": "user", "content": "What's our tech stack and methodology?"},
            {"role": "user", "content": "What should we watch out for this sprint based on past issues?"},
        ],
        "expected_recalls": [
            None,
            None,
            None,
            "React, Agile, 2-week sprints",
            "CI/CD pipeline issues",
        ],
    },
    # --- Conversation 9: Health & Fitness ---
    {
        "id": "conv_09_health",
        "name": "Health Tracking - Personal Context",
        "description": "Tests personal information tracking",
        "turns": [
            {"role": "user", "content": "I'm allergic to peanuts and I prefer low-carb meals."},
            {"role": "user", "content": "I exercise 3 times a week, mostly running."},
            {"role": "user", "content": "Previously I tried a keto diet but it was too restrictive."},
            {"role": "user", "content": "Can you suggest a meal plan considering my dietary needs?"},
            {"role": "user", "content": "What diet should I avoid based on my past experience?"},
        ],
        "expected_recalls": [
            None,
            None,
            None,
            "peanut allergy, low-carb",
            "keto, too restrictive",
        ],
    },
    # --- Conversation 10: Long Context Stress Test ---
    {
        "id": "conv_10_stress",
        "name": "Long Context Stress Test",
        "description": "Tests context window management with many turns",
        "turns": [
            {"role": "user", "content": "I'm building a microservices architecture with Docker."},
            {"role": "user", "content": "Service A handles user authentication using JWT."},
            {"role": "user", "content": "Service B manages product catalog with PostgreSQL."},
            {"role": "user", "content": "Service C handles order processing with RabbitMQ."},
            {"role": "user", "content": "I prefer gRPC over REST for inter-service communication."},
            {"role": "user", "content": "Last time we used REST, latency was a major issue."},
            {"role": "user", "content": "Can you describe the full architecture we've discussed?"},
            {"role": "user", "content": "Why did I choose gRPC and what was the alternative's problem?"},
        ],
        "expected_recalls": [
            None,
            None,
            None,
            None,
            None,
            None,
            "microservices, Docker, JWT, PostgreSQL, RabbitMQ",
            "gRPC, REST, latency",
        ],
    },
]
