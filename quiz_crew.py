from crewai import Agent, Task, Crew, Process, LLM
import os

# Define LLM logic
# Using standard LLM configuration for local Ollama
llm = LLM(
    model="ollama/deepseek-r1:14b",
    base_url="http://localhost:11434",
)

def generate_quiz_questions(topic, num_questions=5):
    # Agent
    quiz_master = Agent(
        role='Quiz Master',
        goal=f'Generate a multiple choice quiz on {topic}.',
        backstory='You are an expert educator creating quizzes to test knowledge.',
        verbose=True,
        allow_delegation=False,
        llm=llm
    )

    # Task
    quiz_task = Task(
        description=f'''
        Generate {num_questions} multiple choice questions on the topic: "{topic}".
        Each question must have 4 options (A, B, C, D) and clearly indicate the correct answer.
        
        You must output ONLY a valid JSON string. Do not use code blocks.
        Format:
        [
            {{
                "id": 1,
                "question": "Question text",
                "options": {{
                    "A": "Option A",
                    "B": "Option B",
                    "C": "Option C",
                    "D": "Option D"
                }},
                "correct_option": "A"
            }}
        ]
        ''',
        expected_output='A JSON array of questions.',
        agent=quiz_master
    )

    # Crew
    crew = Crew(
        agents=[quiz_master],
        tasks=[quiz_task],
        process=Process.sequential,
        verbose=True
    )

    result = crew.kickoff()
    return result
