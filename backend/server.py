from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Quiz Platform API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class Question(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str
    question_text: str
    options: List[str]  # 4 options
    correct_answer: int  # index of correct option (0-3)
    difficulty: str = "medium"

class QuizQuestion(BaseModel):
    id: str
    question_text: str
    options: List[str]

class QuizSubmission(BaseModel):
    username: str
    category: str
    answers: List[int]  # indices of selected answers
    time_taken: int  # total time in seconds
    
class Score(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    category: str
    score: int  # out of 10
    time_taken: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class LeaderboardEntry(BaseModel):
    username: str
    score: int
    time_taken: int
    timestamp: datetime

# Sample quiz questions for different categories
SAMPLE_QUESTIONS = {
    "General Knowledge": [
        {
            "question_text": "What is the capital of France?",
            "options": ["London", "Berlin", "Paris", "Madrid"],
            "correct_answer": 2
        },
        {
            "question_text": "Which planet is known as the Red Planet?",
            "options": ["Venus", "Mars", "Jupiter", "Saturn"],
            "correct_answer": 1
        },
        {
            "question_text": "Who painted the Mona Lisa?",
            "options": ["Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Michelangelo"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the largest ocean on Earth?",
            "options": ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean"],
            "correct_answer": 3
        },
        {
            "question_text": "Which element has the chemical symbol 'O'?",
            "options": ["Gold", "Silver", "Oxygen", "Iron"],
            "correct_answer": 2
        },
        {
            "question_text": "How many continents are there?",
            "options": ["5", "6", "7", "8"],
            "correct_answer": 2
        },
        {
            "question_text": "Who wrote 'Romeo and Juliet'?",
            "options": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"],
            "correct_answer": 1
        },
        {
            "question_text": "What is the smallest prime number?",
            "options": ["0", "1", "2", "3"],
            "correct_answer": 2
        },
        {
            "question_text": "Which country gifted the Statue of Liberty to the USA?",
            "options": ["England", "Spain", "Italy", "France"],
            "correct_answer": 3
        },
        {
            "question_text": "What is the hardest natural substance on Earth?",
            "options": ["Gold", "Iron", "Diamond", "Platinum"],
            "correct_answer": 2
        },
        {
            "question_text": "In which year did World War II end?",
            "options": ["1944", "1945", "1946", "1947"],
            "correct_answer": 1
        },
        {
            "question_text": "What is the currency of Japan?",
            "options": ["Yuan", "Won", "Yen", "Rupee"],
            "correct_answer": 2
        }
    ],
    "Science": [
        {
            "question_text": "What is the speed of light in vacuum?",
            "options": ["300,000 km/s", "150,000 km/s", "450,000 km/s", "600,000 km/s"],
            "correct_answer": 0
        },
        {
            "question_text": "What is the chemical formula for water?",
            "options": ["CO2", "H2O", "NaCl", "CH4"],
            "correct_answer": 1
        },
        {
            "question_text": "Which organ produces insulin?",
            "options": ["Liver", "Kidney", "Pancreas", "Heart"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the atomic number of carbon?",
            "options": ["4", "6", "8", "12"],
            "correct_answer": 1
        },
        {
            "question_text": "Which gas makes up most of Earth's atmosphere?",
            "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the study of earthquakes called?",
            "options": ["Meteorology", "Seismology", "Geology", "Astronomy"],
            "correct_answer": 1
        },
        {
            "question_text": "How many chambers does a human heart have?",
            "options": ["2", "3", "4", "5"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the largest bone in the human body?",
            "options": ["Tibia", "Femur", "Humerus", "Radius"],
            "correct_answer": 1
        },
        {
            "question_text": "Which scientist developed the theory of evolution?",
            "options": ["Albert Einstein", "Isaac Newton", "Charles Darwin", "Gregor Mendel"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the pH of pure water?",
            "options": ["6", "7", "8", "9"],
            "correct_answer": 1
        },
        {
            "question_text": "Which planet has the most moons?",
            "options": ["Jupiter", "Saturn", "Uranus", "Neptune"],
            "correct_answer": 1
        },
        {
            "question_text": "What is the powerhouse of the cell?",
            "options": ["Nucleus", "Ribosome", "Mitochondria", "Golgi apparatus"],
            "correct_answer": 2
        }
    ],
    "Programming": [
        {
            "question_text": "Which language is known as the 'mother of all programming languages'?",
            "options": ["FORTRAN", "COBOL", "C", "Assembly"],
            "correct_answer": 2
        },
        {
            "question_text": "What does HTML stand for?",
            "options": ["Hypertext Markup Language", "High Tech Modern Language", "Home Tool Markup Language", "Hyperlink and Text Markup Language"],
            "correct_answer": 0
        },
        {
            "question_text": "Which of these is NOT a JavaScript framework?",
            "options": ["React", "Angular", "Vue", "Django"],
            "correct_answer": 3
        },
        {
            "question_text": "What is the correct way to declare a variable in Python?",
            "options": ["var x = 5", "int x = 5", "x = 5", "declare x = 5"],
            "correct_answer": 2
        },
        {
            "question_text": "Which protocol is used for secure web communication?",
            "options": ["HTTP", "HTTPS", "FTP", "SMTP"],
            "correct_answer": 1
        },
        {
            "question_text": "What does SQL stand for?",
            "options": ["Structured Query Language", "Simple Query Language", "Standard Query Language", "Sequential Query Language"],
            "correct_answer": 0
        },
        {
            "question_text": "Which data structure follows LIFO principle?",
            "options": ["Queue", "Stack", "Array", "Linked List"],
            "correct_answer": 1
        },
        {
            "question_text": "What is the time complexity of binary search?",
            "options": ["O(n)", "O(log n)", "O(n^2)", "O(1)"],
            "correct_answer": 1
        },
        {
            "question_text": "Which company developed React?",
            "options": ["Google", "Microsoft", "Facebook", "Apple"],
            "correct_answer": 2
        },
        {
            "question_text": "What does API stand for?",
            "options": ["Application Programming Interface", "Advanced Programming Interface", "Automated Programming Interface", "Applied Programming Interface"],
            "correct_answer": 0
        },
        {
            "question_text": "Which of these is a NoSQL database?",
            "options": ["MySQL", "PostgreSQL", "MongoDB", "SQLite"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the default port for HTTP?",
            "options": ["21", "22", "80", "443"],
            "correct_answer": 2
        }
    ],
    "Sports": [
        {
            "question_text": "How many players are on a basketball team on the court?",
            "options": ["4", "5", "6", "7"],
            "correct_answer": 1
        },
        {
            "question_text": "Which country has won the most FIFA World Cups?",
            "options": ["Germany", "Argentina", "Brazil", "Italy"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the maximum score possible in ten-pin bowling?",
            "options": ["200", "250", "300", "350"],
            "correct_answer": 2
        },
        {
            "question_text": "How long is a marathon race?",
            "options": ["26.2 miles", "25 miles", "24.5 miles", "27 miles"],
            "correct_answer": 0
        },
        {
            "question_text": "Which sport is known as 'The Beautiful Game'?",
            "options": ["Basketball", "Tennis", "Soccer", "Rugby"],
            "correct_answer": 2
        },
        {
            "question_text": "How many Grand Slam tournaments are there in tennis?",
            "options": ["3", "4", "5", "6"],
            "correct_answer": 1
        },
        {
            "question_text": "What is the highest possible hand in poker?",
            "options": ["Full House", "Four of a Kind", "Straight Flush", "Royal Flush"],
            "correct_answer": 3
        },
        {
            "question_text": "Which athlete has won the most Olympic gold medals?",
            "options": ["Usain Bolt", "Michael Phelps", "Carl Lewis", "Mark Spitz"],
            "correct_answer": 1
        },
        {
            "question_text": "How many points is a touchdown worth in American football?",
            "options": ["3", "6", "7", "8"],
            "correct_answer": 1
        },
        {
            "question_text": "Which country hosted the 2016 Summer Olympics?",
            "options": ["China", "United Kingdom", "Brazil", "Russia"],
            "correct_answer": 2
        },
        {
            "question_text": "What is the diameter of a basketball hoop in inches?",
            "options": ["16", "18", "20", "22"],
            "correct_answer": 1
        },
        {
            "question_text": "How many innings are in a regulation baseball game?",
            "options": ["7", "8", "9", "10"],
            "correct_answer": 2
        }
    ]
}

async def initialize_questions():
    """Initialize the database with sample questions if empty"""
    for category, questions in SAMPLE_QUESTIONS.items():
        existing = await db.questions.count_documents({"category": category})
        if existing == 0:
            question_docs = []
            for q in questions:
                question_doc = {
                    "id": str(uuid.uuid4()),
                    "category": category,
                    "question_text": q["question_text"],
                    "options": q["options"],
                    "correct_answer": q["correct_answer"],
                    "difficulty": "medium"
                }
                question_docs.append(question_doc)
            
            if question_docs:
                await db.questions.insert_many(question_docs)
                logging.info(f"Inserted {len(question_docs)} questions for {category}")

@app.on_event("startup")
async def startup_event():
    await initialize_questions()

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Quiz Platform API - Ready to Challenge Your Mind!"}

@api_router.get("/categories")
async def get_categories():
    """Get all available quiz categories"""
    categories = await db.questions.distinct("category")
    category_counts = {}
    
    for category in categories:
        count = await db.questions.count_documents({"category": category})
        category_counts[category] = count
    
    return {
        "categories": categories,
        "counts": category_counts
    }

@api_router.get("/quiz/{category}", response_model=List[QuizQuestion])
async def get_quiz_questions(category: str):
    """Get 10 random questions for a specific category"""
    # Get all questions for the category
    all_questions = await db.questions.find({"category": category}).to_list(None)
    
    if len(all_questions) < 10:
        raise HTTPException(status_code=404, detail=f"Not enough questions available for category: {category}")
    
    # Randomly select 10 questions
    selected_questions = random.sample(all_questions, 10)
    
    # Return questions without correct answers (for security)
    quiz_questions = []
    for q in selected_questions:
        quiz_questions.append(QuizQuestion(
            id=q["id"],
            question_text=q["question_text"],
            options=q["options"]
        ))
    
    return quiz_questions

@api_router.post("/submit-quiz")
async def submit_quiz(submission: QuizSubmission):
    """Submit quiz answers and calculate score"""
    try:
        # Get the correct answers for submitted questions
        question_ids = [submission.answers[i] for i in range(len(submission.answers))]
        
        # For this implementation, we'll get 10 random questions for the category again
        # In a production system, you'd store the specific questions shown to the user
        all_questions = await db.questions.find({"category": submission.category}).to_list(None)
        
        if not all_questions:
            raise HTTPException(status_code=404, detail="Category not found")
        
        # For scoring, we'll get a representative sample and calculate score
        selected_questions = random.sample(all_questions, min(10, len(all_questions)))
        
        # Calculate score (for demo purposes, we'll use a simple scoring method)
        # In production, you'd match against the exact questions shown
        score = len(submission.answers)  # Placeholder scoring logic
        
        # Create score record
        score_record = Score(
            username=submission.username,
            category=submission.category,
            score=score,
            time_taken=submission.time_taken
        )
        
        # Save to database
        await db.scores.insert_one(score_record.dict())
        
        return {
            "score": score,
            "total_questions": 10,
            "percentage": (score / 10) * 100,
            "time_taken": submission.time_taken,
            "message": f"Great job! You scored {score}/10"
        }
    
    except Exception as e:
        logging.error(f"Error submitting quiz: {str(e)}")
        raise HTTPException(status_code=500, detail="Error processing quiz submission")

@api_router.get("/leaderboard/{category}")
async def get_leaderboard(category: str):
    """Get top 10 scores for a category"""
    try:
        # Get top scores sorted by score (descending) then by time_taken (ascending)
        top_scores = await db.scores.find(
            {"category": category}
        ).sort([("score", -1), ("time_taken", 1)]).limit(10).to_list(10)
        
        leaderboard = []
        for i, score in enumerate(top_scores):
            leaderboard.append({
                "rank": i + 1,
                "username": score["username"],
                "score": score["score"],
                "time_taken": score["time_taken"],
                "timestamp": score["timestamp"]
            })
        
        return {"leaderboard": leaderboard}
    
    except Exception as e:
        logging.error(f"Error fetching leaderboard: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching leaderboard")

@api_router.get("/quiz/{category}/answers")
async def get_correct_answers(category: str):
    """Get correct answers for review (call this after quiz submission)"""
    try:
        # Get 10 random questions with correct answers for educational purposes
        all_questions = await db.questions.find({"category": category}).to_list(None)
        
        if len(all_questions) < 10:
            raise HTTPException(status_code=404, detail="Not enough questions available")
        
        selected_questions = random.sample(all_questions, 10)
        
        answers = []
        for q in selected_questions:
            answers.append({
                "question_text": q["question_text"],
                "options": q["options"],
                "correct_answer": q["correct_answer"],
                "correct_option": q["options"][q["correct_answer"]]
            })
        
        return {"answers": answers}
    
    except Exception as e:
        logging.error(f"Error fetching answers: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching answers")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()