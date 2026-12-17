
from typing import Literal
from pydantic import BaseModel, Field


# Define the structure of an individual quiz question
class QuizQuestion(BaseModel):
    question: str

    options: list[str] = Field(
        min_length=4,
        max_length=4
    )

    correct_answer: int = Field(
        ge=0,
        le=3
    )

    explanation: str


# Define the structure of the complete quiz
class Quiz(BaseModel):
    topic: str

    difficulty: Literal[
        "beginner",
        "intermediate",
        "advanced"
    ]

    questions: list[QuizQuestion] = Field(min_length=1)

import os
from openai import OpenAI
from prompts import get_explanation_prompt


def generate_quiz(
    topic: str,
    context: str,
    difficulty: str,
    num_questions: int = 5
) -> dict:
    """Generate a structured quiz based on the provided context."""

    difficulty = difficulty.strip().lower()

    # Validate inputs
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if not context.strip():
        raise ValueError("Context cannot be empty.")

    if num_questions < 1:
        raise ValueError("Number of questions must be positive.")

    # Retrieve difficulty-specific instructions
    difficulty_prompt = get_explanation_prompt(difficulty)

    # Initialize OpenAI client
    client = OpenAI()

    # Create quiz generation instructions
    quiz_prompt = f"""
    {difficulty_prompt}

    Generate exactly {num_questions} multiple-choice questions.

    Requirements:
    - Use only information supported by the provided context.
    - Match the selected difficulty level.
    - Include exactly four options per question.
    - Include only one correct answer per question.
    - Use a correct answer index between 0 and 3.
    - Provide an explanation for each correct answer.
    - Avoid duplicate questions.
    """

    # Generate structured output
    response = client.responses.parse(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        input=[
            {
                "role": "system",
                "content": quiz_prompt
            },
            {
                "role": "user",
                "content": f"""
                Topic: {topic}
                Difficulty: {difficulty}

                Context:
                {context}
                """
            }
        ],
        text_format=Quiz
    )

    quiz = response.output_parsed

    # Check that a valid quiz was returned
    if quiz is None:
        raise ValueError("Unable to generate a valid quiz.")

    # Validate the number of generated questions
    if len(quiz.questions) != num_questions:
        raise ValueError("Incorrect number of questions generated.")

    # Validate topic and difficulty
    if quiz.topic.strip().lower() != topic.strip().lower():
        raise ValueError("Generated topic does not match requested topic.")

    if quiz.difficulty != difficulty:
        raise ValueError("Generated difficulty does not match.")

    # Return the validated quiz as a dictionary
    return quiz.model_dump()
