Level 2 Chat Replier

This project is an emotionally-aware chat replier with a Streamlit UI and a FastAPI backend. It uses pretrained models for emotion detection, context retrieval, and reply generation to suggest personalized, context-aware responses.

Project Structure

level2-chat-replier/
├── data/
│   └── chat_history.json
├── src/
│   ├── api/
│   │   └── main.py
│   ├── db/
│   │   └── chat_manager.py
│   ├── embeddings/
│   │   ├── build_embeddings.py
│   │   └── retriever.py
│   ├── emotion/
│   │   └── detect_emotion.py
│   └── generation/
│       └── generate_reply.py
├── ui/
│   └── app.py
├── requirements.txt
├── test_gemini.py
└── README.md


How to Set Up and Run (Master Reset Guide)

Follow these steps exactly to ensure a clean setup.

Step 1: Delete the Old Project Folder

If you have an existing level2-chat-replier folder, delete it completely to remove any old or corrupted files.

Unzip the new project file you just downloaded.

Step 2: Set up the Python Virtual Environment

Open a new Command Prompt (or Terminal).

Navigate to the project directory. Replace C:\path\to\your\folder with the actual path where you unzipped the project.

cd C:\path\to\your\folder\level2-chat-replier


Create a new virtual environment. This creates an isolated "toolbox" for our project.

python -m venv venv


Activate the virtual environment. You must do this every time you open a new terminal for this project.

venv\Scripts\activate


You will see (venv) appear at the beginning of your command prompt line.

Step 3: Install All Required Packages

With your virtual environment active, install all the necessary libraries from the requirements.txt file.

pip install -r requirements.txt


Step 4: Run the Application

You will need two separate Command Prompt windows, both with the virtual environment activated (venv\Scripts\activate).

Window 1: Start the Backend Server

Set your Google API Key. You must do this every time you open a new terminal. Use your new, valid API key.

set GOOGLE_API_KEY=your_new_api_key_goes_here


Start the FastAPI server.

uvicorn src.api.main:app --reload


You should see a message that the server is running on http://127.0.0.1:8000. Leave this window running.

Window 2: Start the Frontend UI

Open a second, new Command Prompt window.

Navigate to the project directory again.

cd C:\path\to\your\folder\level2-chat-replier


Activate the virtual environment in this window too.

venv\Scripts\activate


Start the Streamlit app.

streamlit run ui/app.py


This will automatically open a new tab in your web browser with the chat application. The application is now ready to use!