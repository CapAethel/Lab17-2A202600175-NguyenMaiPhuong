# Multi-Memory Agent Benchmark Report

**Generated**: 2026-04-24 12:21:53
**Conversations Tested**: 10

## 1. Overall Summary

| Metric                  |   Memory Agent | No-Memory Agent   | Difference   |
|-------------------------|----------------|-------------------|--------------|
| Avg Response Relevance  |          0.943 | 0.933             | +0.011       |
| Avg Context Utilization |          0.692 | N/A               | N/A          |
| Total Tokens Used       |      33718     | 76,087            | +42,369      |

## 2. Per-Conversation Results

| Conversation                              |   Avg Relevance (Mem) |   Avg Relevance (No-Mem) |   Context Util |   Mem Tokens |   No-Mem Tokens |
|-------------------------------------------|-----------------------|--------------------------|----------------|--------------|-----------------|
| User Preferences Recall                   |                 1     |                    0.875 |          0.525 |          897 |             744 |
| Factual Context Continuity                |                 1     |                    1     |          0.75  |        5,976 |           6,007 |
| Experience-Based Recall                   |                 1     |                    1     |          0.75  |        2,735 |           4,049 |
| Shopping Assistant - Mixed Memory         |                 1     |                    1     |          0.68  |        3,007 |           3,541 |
| Technical Deep Dive                       |                 0.917 |                    1     |          0.6   |        5,812 |           7,317 |
| Travel Planning - Preference + Experience |                 0.767 |                    0.833 |          0.68  |        2,260 |           6,378 |
| Study Session - Progressive Context       |                 1     |                    1     |          0.75  |        4,263 |           6,430 |
| Project Management - Multi-Context        |                 0.8   |                    0.8   |          0.68  |        1,985 |           8,478 |
| Health Tracking - Personal Context        |                 1     |                    0.9   |          0.74  |        2,385 |           7,610 |
| Long Context Stress Test                  |                 0.95  |                    0.95  |          0.762 |        4,398 |          25,533 |

## 3. Memory Hit Rate Analysis

| Memory Backend   | Avg Hit Rate   |
|------------------|----------------|
| Buffer           | 78.2%          |
| Longterm         | 0.0%           |
| Episodic         | 10.0%          |
| Semantic         | 74.7%          |
| Overall          | 63.1%          |

## 4. Token Budget Breakdown

### User Preferences Recall
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          122 |               33 |         155 |              31 |                  55 |             86 |
|      2 |          183 |               42 |         225 |             104 |                  88 |            192 |
|      3 |          242 |                7 |         249 |             207 |                  33 |            240 |
|      4 |          252 |               16 |         268 |             183 |                  43 |            226 |

### Factual Context Continuity
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          119 |              320 |         439 |              28 |                 502 |            530 |
|      2 |          805 |              326 |        1131 |             546 |                 633 |           1179 |
|      3 |         1498 |              411 |        1909 |            1200 |                 740 |           1940 |
|      4 |         1908 |              589 |        2497 |            1445 |                 913 |           2358 |

### Experience-Based Recall
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          127 |              296 |         423 |              36 |                 636 |            672 |
|      2 |          778 |               76 |         854 |             693 |                 411 |           1104 |
|      3 |          637 |               56 |         693 |            1127 |                 279 |           1406 |
|      4 |          711 |               54 |         765 |             761 |                 106 |            867 |

### Shopping Assistant - Mixed Memory
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          117 |               47 |         164 |              26 |                  49 |             75 |
|      2 |          196 |               86 |         282 |              97 |                 238 |            335 |
|      3 |          464 |              286 |         750 |             359 |                 440 |            799 |
|      4 |          730 |               89 |         819 |             750 |                 264 |           1014 |
|      5 |          637 |              355 |         992 |             772 |                 546 |           1318 |

### Technical Deep Dive
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          122 |              551 |         673 |              31 |                 731 |            762 |
|      2 |         1277 |              561 |        1838 |             782 |                 830 |           1612 |
|      3 |         1287 |              128 |        1415 |            1633 |                 783 |           2416 |
|      4 |         1418 |              468 |        1886 |            1683 |                 844 |           2527 |

### Travel Planning - Preference + Experience
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          119 |               60 |         179 |              28 |                 386 |            414 |
|      2 |          210 |               51 |         261 |             435 |                 357 |            792 |
|      3 |          421 |              185 |         606 |             814 |                 660 |           1474 |
|      4 |          473 |               56 |         529 |            1086 |                 640 |           1726 |
|      5 |          594 |               91 |         685 |            1364 |                 608 |           1972 |

### Study Session - Progressive Context
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          120 |               63 |         183 |              29 |                 415 |            444 |
|      2 |          298 |              508 |         806 |             465 |                 849 |           1314 |
|      3 |          847 |              553 |        1400 |            1336 |                 809 |           2145 |
|      4 |         1406 |              468 |        1874 |            1731 |                 796 |           2527 |

### Project Management - Multi-Context
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          123 |               47 |         170 |              32 |                 637 |            669 |
|      2 |          200 |               68 |         268 |             689 |                 720 |           1409 |
|      3 |          399 |               62 |         461 |            1429 |                 739 |           2168 |
|      4 |          403 |               47 |         450 |            1524 |                 614 |           2138 |
|      5 |          351 |              285 |         636 |            1419 |                 675 |           2094 |

### Health Tracking - Personal Context
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          120 |               58 |         178 |              29 |                 511 |            540 |
|      2 |          286 |               49 |         335 |             559 |                 557 |           1116 |
|      3 |          278 |               73 |         351 |            1136 |                 706 |           1842 |
|      4 |          489 |              282 |         771 |            1331 |                 738 |           2069 |
|      5 |          657 |               93 |         750 |            1512 |                 531 |           2043 |

### Long Context Stress Test
|   Turn |   Mem Prompt |   Mem Completion |   Mem Total |   No-Mem Prompt |   No-Mem Completion |   No-Mem Total |
|--------|--------------|------------------|-------------|-----------------|---------------------|----------------|
|      1 |          118 |               58 |         176 |              27 |                 845 |            872 |
|      2 |          279 |               96 |         375 |             888 |                1184 |           2072 |
|      3 |          407 |               84 |         491 |            2089 |                1586 |           3675 |
|      4 |          523 |               90 |         613 |            2830 |                1606 |           4436 |
|      5 |          441 |               87 |         528 |            3255 |                1513 |           4768 |
|      6 |          435 |               92 |         527 |            3185 |                 700 |           3885 |
|      7 |          717 |              239 |         956 |            2279 |                1005 |           3284 |
|      8 |          595 |              137 |         732 |            1774 |                 767 |           2541 |

## 5. Detailed Turn Analysis (Sample)

### User Preferences Recall
*Tests long-term memory for user preferences*

**Turn 1**: My name is Phuong and I prefer Python over JavaScript.
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: preference, Sources: []

**Turn 2**: I also like dark mode in all my applications.
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: preference, Sources: ['buffer']

**Turn 3**: What programming language do I prefer?
- Expected recall: `Python`
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: preference, Sources: ['buffer']

**Turn 4**: What's my name and what UI preference do I have?
- Expected recall: `Phuong, dark mode`
- Memory relevance: 1.00
- No-memory relevance: 0.50
- Intent: preference, Sources: ['buffer']

### Factual Context Continuity
*Tests semantic memory for maintaining factual context*

**Turn 1**: Tell me about LangGraph and its key concepts.
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: factual, Sources: []

**Turn 2**: How does LangGraph handle state management?
- Expected recall: `LangGraph, state`
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: factual, Sources: ['buffer', 'semantic']

**Turn 3**: Can you explain the relationship between nodes and edges in LangGraph?
- Expected recall: `nodes, edges, LangGraph`
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: factual, Sources: ['buffer', 'semantic']

**Turn 4**: Based on what we discussed, how would I build a simple chatbot with LangGraph?
- Expected recall: `chatbot, LangGraph, state, nodes`
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: general, Sources: ['buffer', 'semantic']

### Experience-Based Recall
*Tests episodic memory for past experience recall*

**Turn 1**: Last time I tried to deploy a Flask app to AWS, I got a timeout error.
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: experience, Sources: []

**Turn 2**: The solution was to increase the Lambda timeout to 30 seconds.
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: general, Sources: ['buffer', 'semantic']

**Turn 3**: Now I'm deploying another app. What happened last time I deployed to AWS?
- Expected recall: `timeout, Flask, AWS`
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: experience, Sources: ['buffer', 'episodic']

**Turn 4**: What was the solution to that deployment issue?
- Expected recall: `Lambda timeout, 30 seconds`
- Memory relevance: 1.00
- No-memory relevance: 1.00
- Intent: general, Sources: ['buffer', 'semantic']
