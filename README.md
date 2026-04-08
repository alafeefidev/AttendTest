# AttendTest
AttendTest introduces a web-based smart attendance and test system. Artificial Intelligence will generate short quizzes from lecture content. By completing these quizzes, students not only prove their presence but also demonstrate active recall of the material. This approach ensures that attendance tracking contributes directly to learning engagement

## AttendTest Flow
1. Lecturer uploads files (PPTX, notes, ...)
2. AI system process the files in background and generates the question bank
3. Lecturer reviews questions and removes unwanted questions
4. Lecturer presses start to start the quiz
5. System sort the questions randomly to each student
6. Student answers the questions (only 3), if wrong answer the system shows the correct and have one more chance then done
7. Lecturer views analytics of students understandings and where they are weak with AI summary

## Technology
1. FastAPI for the backend API router and handler
2. SQLite for the database using aiosqlite driver
3. NiceGUI for the web interface
4. RAG for text extractions and generating questions from lecturer files