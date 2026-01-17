#!/usr/bin/env bash
# Example requests to test the lecturequery API

BASE_URL="http://localhost:8000"

# 1. Create a lecture
echo "Creating a lecture..."
LECTURE_RESPONSE=$(curl -s -X POST "$BASE_URL/lectures" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python Fundamentals",
    "description": "Introduction to Python programming concepts"
  }')

echo "Lecture Response:"
echo "$LECTURE_RESPONSE" | jq .
LECTURE_ID=$(echo "$LECTURE_RESPONSE" | jq -r '.id')

# 2. Create a transcript for the lecture
echo -e "\nCreating a transcript for lecture $LECTURE_ID..."
TRANSCRIPT_RESPONSE=$(curl -s -X POST "$BASE_URL/lectures/$LECTURE_ID/transcript" \
  -H "Content-Type: application/json" \
  -d '{
    "full_text": "Welcome to Python Fundamentals. In this lecture, we will cover variables, data types, and functions.",
    "segments": [
      {
        "start": 0.0,
        "end": 3.5,
        "text": "Welcome to Python Fundamentals."
      },
      {
        "start": 3.5,
        "end": 8.2,
        "text": "In this lecture, we will cover variables, data types, and functions."
      }
    ]
  }')

echo "Transcript Response:"
echo "$TRANSCRIPT_RESPONSE" | jq .

# 3. Try creating a transcript for a non-existent lecture (should error)
echo -e "\nTrying to create a transcript for non-existent lecture (should fail)..."
ERROR_RESPONSE=$(curl -s -X POST "$BASE_URL/lectures/9999/transcript" \
  -H "Content-Type: application/json" \
  -d '{
    "full_text": "This should fail",
    "segments": []
  }')

echo "Error Response:"
echo "$ERROR_RESPONSE" | jq .
