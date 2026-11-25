# Ielts Scoring API

An interactive web application designed to help learners prepare for the IELTS exam through engaging mini-games.

## Key Features
- **Gamified Vocabulary & Grammar:** Flashcard battles, word-matching puzzles, and timed quizzes tailored to IELTS Band 5.0–8.5+.
- **Skill-Based Mini-Games:**
  - *Listening Sprint:* Audio-based fill-in-the-blank and speed comprehension challenges.
  - *Reading Escape:* Timed skimming and scanning puzzles based on academic passages.
  - *Speaking & Writing Prompts:* Daily prompt roulette with instant rubric checklists and sample answers.
- **Progression & Rewards System:** Earn XP, maintain daily streaks, unlock badges, and climb weekly leaderboards.
- **Personalized Dashboard:** Track accuracy rates across all four IELTS skills (Listening, Reading, Writing, Speaking) and review weak areas.

## Tech Stack
- **Frontend:** React, Tailwind CSS
- **Backend:** Node.js, FastAPI
- **Database & Auth:** Firebase Auth
- **Storage & Media:** Firebase Firestore (for listening audio files)

## Getting Started

### Prerequisites
- Python
- Git

### Installation
```bash
# 1. Clone the repository
git clone https://github.com

# 2. Navigate to the project folder
cd backend

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
python train_model.py

# 5. Run the API python
python app.py
```


Warning
If api is not run, we can use this:
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& "c:\Users\dinhn\OneDrive\Máy tính\Ielts\venv\Scripts\Activate.ps1")

## Usage
Provide basic usage instructions, code examples, or screenshots/GIFs of the app in action.

## Project Structure
```text
IeltsScoringTest/
├── backend/
│   ├── app.py               # Flask API and scoring endpoints
│   ├── features.py          # Linguistic feature extractor
│   ├── rubric_scorer.py     # IELTS rubric and feedback logic
│   ├── train_model.py       # Training pipeline for the XGBoost model
│   ├── requirements.txt     # Python dependencies
│   └── models/
│       └── xgb_ielts_model.pkl
├── data/
│   └── ielts_writing_dataset.csv
├── .github/
│   └── workflows/
│       └── docker-ci-cd.yml # Docker build, smoke test, and image push
├── .dockerignore
├── Dockerfile               # Flask API container image
├── docker-compose.yml       # Docker Compose service configuration
└── README.md
```

## Contributing
Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com).

## License
Distributed under the **MIT License**. See `LICENSE` for more information.

## Contact
- **Developer:** DINH NGUYEN HOANG ANH
- **GitHub:** [@username](https://github.com)
- **Email:** dinhnguyenhoanganh1704@gmail.com