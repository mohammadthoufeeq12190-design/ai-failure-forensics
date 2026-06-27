# API Examples & Usage Guide

This document provides practical examples of using the AI Failure Forensics API.

## Table of Contents

1. [Basic Examples](#basic-examples)
2. [Complex Pipelines](#complex-pipelines)
3. [Error Scenarios](#error-scenarios)
4. [Data Export](#data-export)

## Basic Examples

### 1. Simple Classification Pipeline

```bash
curl -X POST http://localhost:8000/api/v1/execute-pipeline \
  -H "Content-Type: application/json" \
  -d '{
    "request_name": "Sentiment Classification",
    "user_id": "user_001",
    "input_data": {
      "text": "I absolutely love this product! Best purchase ever."
    },
    "steps": [
      {
        "name": "Classify Sentiment",
        "type": "llm",
        "config": {
          "prompt": "Classify the sentiment of this text as positive, negative, or neutral. Text: {text}",
          "model": "gpt-4-turbo-preview"
        }
      }
    ]
  }'
```

Response:
```json
{
  "trace_id": "abc123-def456-ghi789",
  "request_name": "Sentiment Classification",
  "status": "success",
  "total_latency_ms": 1250.5,
  "total_tokens_used": 45,
  "steps": [
    {
      "step_index": 0,
      "step_name": "Classify Sentiment",
      "status": "success",
      "latency_ms": 1200.0,
      "input_tokens": 20,
      "output_tokens": 5,
      "total_tokens": 25
    }
  ],
  "final_output": {
    "content": "positive"
  }
}
```

### 2. Multi-Step Extraction Pipeline

```bash
curl -X POST http://localhost:8000/api/v1/execute-pipeline \
  -H "Content-Type: application/json" \
  -d '{
    "request_name": "Entity Extraction",
    "input_data": {
      "document": "John Smith works at Microsoft in Seattle. His email is john@microsoft.com"
    },
    "steps": [
      {
        "name": "Extract Entities",
        "type": "llm",
        "config": {
          "prompt": "Extract names, companies, locations, and emails from: {document}",
          "model": "gpt-4-turbo-preview"
        }
      },
      {
        "name": "Parse JSON",
        "type": "processing",
        "config": {
          "parser": "json"
        }
      }
    ]
  }'
```

### 3. Validation + Classification Pipeline

```bash
curl -X POST http://localhost:8000/api/v1/execute-pipeline \
  -H "Content-Type: application/json" \
  -d '{
    "request_name": "Content Moderation",
    "input_data": {
      "content": "This is a user-generated comment."
    },
    "steps": [
      {
        "name": "Validate Input",
        "type": "validation",
        "config": {
          "required_fields": {
            "content": {"type": "string", "required": true}
          }
        }
      },
      {
        "name": "Check Moderation",
        "type": "llm",
        "config": {
          "prompt": "Determine if this content is appropriate or contains harmful material: {content}",
          "model": "gpt-4-turbo-preview"
        }
      }
    ]
  }'
```

## Complex Pipelines

### 4. Multi-Stage Analysis Pipeline

```python
import requests
import json

API_URL = "http://localhost:8000/api/v1"

# Define complex pipeline
pipeline = {
    "request_name": "Advanced Document Analysis",
    "user_id": "analyst_001",
    "input_data": {
        "document": """
        The quarterly earnings report shows a 15% increase in revenue.
        Market expansion in Asia-Pacific region drove growth.
        We expect continued momentum in Q3.
        """
    },
    "steps": [
        {
            "name": "Summarize",
            "type": "llm",
            "config": {
                "prompt": "Summarize the following document in 2-3 sentences:\n{document}",
                "model": "gpt-4-turbo-preview"
            }
        },
        {
            "name": "Extract Key Metrics",
            "type": "llm",
            "config": {
                "prompt": "Extract all numerical metrics and percentages from: {document}",
                "model": "gpt-4-turbo-preview"
            }
        },
        {
            "name": "Sentiment Analysis",
            "type": "llm",
            "config": {
                "prompt": "Classify the overall sentiment as positive, negative, or neutral: {document}",
                "model": "gpt-4-turbo-preview"
            }
        }
    ]
}

# Execute pipeline
response = requests.post(f"{API_URL}/execute-pipeline", json=pipeline)
result = response.json()

print(f"Trace ID: {result['trace_id']}")
print(f"Status: {result['status']}")
print(f"Total Latency: {result['total_latency_ms']}ms")
print(f"Tokens Used: {result['total_tokens_used']}")

# Print step results
for i, step in enumerate(result['steps']):
    print(f"\nStep {i}: {step['step_name']}")
    print(f"  Status: {step['status']}")
    print(f"  Latency: {step['latency_ms']}ms")
    print(f"  Tokens: {step['total_tokens']}")
```

### 5. Chained Output Pipeline

```python
# Pipeline where output of one step is input to the next

pipeline = {
    "request_name": "Chained Analysis",
    "input_data": {
        "raw_text": "The AI market is growing rapidly with applications in healthcare, finance, and education."
    },
    "steps": [
        {
            "name": "Extract Topics",
            "type": "llm",
            "config": {
                "prompt": "List the main topics in this text: {raw_text}",
                "model": "gpt-4-turbo-preview"
            }
        },
        {
            "name": "Analyze Industries",
            "type": "llm",
            "config": {
                "prompt": "For each industry mentioned, provide a brief analysis of AI applications. Industries: {output}",
                "model": "gpt-4-turbo-preview"
            }
        }
    ]
}

response = requests.post(f"{API_URL}/execute-pipeline", json=pipeline)
```

## Error Scenarios

### 6. Handling Failed Pipelines

```python
# Execute a pipeline that will fail
pipeline = {
    "request_name": "Intentional Failure",
    "input_data": {
        "text": "Sample text"
    },
    "steps": [
        {
            "name": "Invalid Step",
            "type": "llm",
            "config": {
                "prompt": "Process: {missing_field}",  # Field doesn't exist in input
                "model": "gpt-4-turbo-preview"
            }
        }
    ]
}

response = requests.post(f"{API_URL}/execute-pipeline", json=pipeline)
result = response.json()

print(f"Status: {result['status']}")  # "failed"
print(f"Failed Step: {result['failed_step_index']}")

# Get detailed root cause analysis
trace_id = result['trace_id']
trace_response = requests.get(f"{API_URL}/traces/{trace_id}")
trace = trace_response.json()

if trace.get('root_cause_analysis'):
    rca = trace['root_cause_analysis']
    print(f"\nRoot Cause Analysis:")
    print(f"Primary Issue: {rca['primary_issue']}")
    print(f"Contributing Factors: {rca['contributing_factors']}")
    print(f"Recommended Actions:")
    for action in rca['recommended_actions']:
        print(f"  - {action}")
```

### 7. Token Limit Scenario

```python
# Pipeline that might exceed token limits
pipeline = {
    "request_name": "Large Document Processing",
    "input_data": {
        "document": "x" * 10000  # Very long text
    },
    "steps": [
        {
            "name": "Summarize Large Doc",
            "type": "llm",
            "config": {
                "prompt": "Summarize in 100 words: {document}",
                "model": "gpt-4-turbo-preview"
            }
        }
    ]
}

response = requests.post(f"{API_URL}/execute-pipeline", json=pipeline)
result = response.json()

# Check if tokens exceeded
print(f"Tokens Used: {result['total_tokens_used']}")
print(f"Max Allowed: 4096")  # From config

if result['total_tokens_used'] > 4096:
    # Get trace details for analysis
    trace = requests.get(f"{API_URL}/traces/{result['trace_id']}").json()
    rca = trace.get('root_cause_analysis', {})
    if rca.get('primary_issue') == 'token_limit_exceeded':
        print("Token limit exceeded - consider splitting document")
```

## Data Export

### 8. Export Evaluation Dataset

```python
# Export failed cases for fine-tuning
response = requests.post(
    f"{API_URL}/evaluation-datapoints/export",
    json={"format": "jsonl"}
)

if response.status_code == 200:
    data = response.json()
    
    # Save to file
    with open("evaluation_dataset.jsonl", "w") as f:
        f.write(data['content'])
    
    print(f"Exported {data['count']} datapoints")
```

### 9. Analyze Evaluation Dataset

```python
# Get evaluation datapoints and analyze
response = requests.get(f"{API_URL}/evaluation-datapoints?limit=100")
datapoints = response.json()

# Group by issue category
from collections import defaultdict

issues = defaultdict(list)
for dp in datapoints:
    issues[dp['issue_category']].append(dp)

# Analyze patterns
for category, dps in issues.items():
    print(f"\n{category}: {len(dps)} cases")
    print(f"  Average difficulty: {sum(d['difficulty_level'] for d in dps) / len(dps)}")
    print(f"  Steps affected:")
    steps = set(d['step_name'] for d in dps)
    for step in steps:
        count = sum(1 for d in dps if d['step_name'] == step)
        print(f"    - {step}: {count}")
```

### 10. Generate Improvement Report

```python
# Analyze failures to identify improvements
response = requests.get(f"{API_URL}/traces?limit=100&status=failed")
failed_traces = response.json()

improvements = {
    "prompt_errors": 0,
    "hallucinations": 0,
    "extraction_failures": 0,
    "misclassifications": 0,
    "other": 0
}

for trace in failed_traces:
    trace_detail = requests.get(f"{API_URL}/traces/{trace['trace_id']}").json()
    rca = trace_detail.get('root_cause_analysis', {})
    
    issue = rca.get('primary_issue', 'other')
    if 'prompt' in issue.lower():
        improvements['prompt_errors'] += 1
    elif 'hallucination' in issue.lower():
        improvements['hallucinations'] += 1
    elif 'extraction' in issue.lower():
        improvements['extraction_failures'] += 1
    elif 'classification' in issue.lower():
        improvements['misclassifications'] += 1
    else:
        improvements['other'] += 1

print("Failure Analysis Report")
print("=" * 50)
for category, count in sorted(improvements.items(), key=lambda x: x[1], reverse=True):
    print(f"{category}: {count} failures")
    if count > 0:
        percentage = (count / len(failed_traces)) * 100
        print(f"  ({percentage:.1f}% of failures)")
```

## Best Practices

### Use Trace IDs for Debugging

```python
# Always save trace ID for later reference
trace_id = result['trace_id']
print(f"Save this trace ID for reference: {trace_id}")

# Later, retrieve and analyze
trace = requests.get(f"{API_URL}/traces/{trace_id}").json()
```

### Monitor Token Usage

```python
# Track tokens to control costs
traces = requests.get(f"{API_URL}/traces?limit=1000").json()

total_tokens = sum(t['total_tokens_used'] for t in traces)
avg_tokens = total_tokens / len(traces) if traces else 0

print(f"Total tokens used: {total_tokens:,}")
print(f"Average per request: {avg_tokens:.0f}")
print(f"Estimated cost: ${total_tokens / 1000 * 0.01:.2f}")  # Rough estimate
```

### Regular Export & Analysis

```python
# Weekly export for analysis
from datetime import datetime

filename = f"evaluation_dataset_{datetime.now().strftime('%Y%m%d')}.jsonl"

response = requests.post(
    f"{API_URL}/evaluation-datapoints/export",
    json={"format": "jsonl"}
)

with open(filename, "w") as f:
    f.write(response.json()['content'])

print(f"Exported to {filename}")
```

---

For more information, see the main [README.md](README.md)
