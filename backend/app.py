from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import pickle
import os
import google.generativeai as genai

app = Flask(__name__)
CORS(app)

# Attempt to load models at startup
try:
    with open('models/idea_model.pkl', 'rb') as f:
        dt1 = pickle.load(f)
    with open('models/model1_cols.pkl', 'rb') as f:
        model1_cols = pickle.load(f)

    with open('models/folder_model.pkl', 'rb') as f:
        dt2 = pickle.load(f)
    with open('models/model2_cols.pkl', 'rb') as f:
        model2_cols = pickle.load(f)
    print("SUCCESS: Both models and their columns loaded from 'models/' folder.")
except Exception as e:
    print(f"CRITICAL ERROR: Models not found or failed to load. Please run train.py first. Reason: {e}")
    import traceback
    traceback.print_exc()
    dt1 = None
    dt2 = None
    model1_cols = []
    model2_cols = []

# Keywords list for idea scoring
TECH_KEYWORDS = ['ai', 'ml', 'machine learning', 'blockchain', 'iot', 'data', 'cloud', 'cybersecurity', 'smart', 'automated', 'predictive', 'api', 'vision', 'nlp', 'deep learning']

@app.route('/predict-idea', methods=['POST'])
def predict_idea():
    if not dt1:
        return jsonify({'error': 'Prediction models are not loaded.'}), 500

    data = request.json
    idea_text = data.get('idea', '').lower()
    domain = data.get('domain', 'Other')

    num_words = len(idea_text.split())
    kw_count = sum(1 for kw in TECH_KEYWORDS if kw in idea_text)

    # Prepare DataFrame for inference
    input_data = {'num_words': [num_words], 'kw_count': [kw_count]}
    input_df = pd.DataFrame(input_data)
    
    # Assign dummy columns for domain
    domain_col = f'idea_domain_{domain}'
    for col in model1_cols:
        if col not in input_df.columns:
            if col == domain_col:
                input_df[col] = 1
            else:
                input_df[col] = 0

    input_df = input_df[model1_cols] # reorder columns
    score = dt1.predict(input_df)[0]
    return jsonify({'score': float(score)})


@app.route('/predict-folder', methods=['POST'])
def predict_folder():
    if not dt2:
        return jsonify({'error': 'Prediction models are not loaded.'}), 500

    if 'files' not in request.files:
        return jsonify({'error': 'No files provided. Make sure field name is "files"'}), 400
        
    files = request.files.getlist('files')
    if not files or files[0].filename == '':
        return jsonify({'error': 'No files selected.'}), 400
    
    num_files = len(files)
    total_loc = 0
    technologies = set()
    has_readme = 0
    readme_length = 0
    has_git = 0
    has_docker = 0
    
    for file in files:
        filename = file.filename.lower()
        
        # Check components
        if 'readme' in filename:
            has_readme = 1
            content = file.read()
            readme_length = len(content)
        elif '.git' in filename:
            has_git = 1
        elif 'dockerfile' in filename or 'docker-compose' in filename:
            has_docker = 1
            
        # Tech tracking based on extensions or package files
        if filename.endswith('.py'): technologies.add('Python')
        if filename.endswith('.js') or filename.endswith('.ts'): technologies.add('JavaScript/TypeScript')
        if filename.endswith('.html'): technologies.add('HTML')
        if filename.endswith('.css'): technologies.add('CSS')
        if filename.endswith('.java'): technologies.add('Java')
        if filename.endswith('.cpp') or filename.endswith('.c'): technologies.add('C/C++')
        if filename.endswith('.go'): technologies.add('Go')
        if filename.endswith('.rs'): technologies.add('Rust')
        if 'package.json' in filename: technologies.add('Node.js (npm)')
        if 'requirements.txt' in filename: technologies.add('Python (pip)')
            
        # Lines of code (approximate by counting newlines)
        if hasattr(file, 'seek'): file.seek(0)
        try:
            content = file.read()
            if isinstance(content, bytes):
                total_loc += content.count(b'\n')
        except Exception as e:
            pass
            
    num_technologies = len(technologies) if len(technologies) > 0 else 1

    input_df = pd.DataFrame([{
        'num_files': num_files,
        'total_loc': total_loc,
        'num_technologies': num_technologies,
        'has_readme': has_readme,
        'readme_length': readme_length,
        'has_git': has_git,
        'has_docker': has_docker
    }])

    # Ensure all columns required by the model are present and in the correct order
    for col in model2_cols:
        if col not in input_df.columns:
            input_df[col] = 0
    input_df = input_df[model2_cols]
    
    score = dt2.predict(input_df)[0]
    
    return jsonify({
        'score': float(score),
        'metrics': {
            'num_files': num_files,
            'total_loc': total_loc,
            'technologies_detected': list(technologies)
        }
    })

@app.route('/suggest-improvements', methods=['POST'])
def suggest_improvements():
    data = request.json
    idea_text = data.get('idea', '')
    domain = data.get('domain', 'Other')
    score = data.get('score', 0)
    api_key = data.get('api_key', None)
    
    key_to_use = api_key or os.environ.get("GEMINI_API_KEY", None)
    
    # If a key is provided, use Google Gemini
    if key_to_use:
        try:
            genai.configure(api_key=key_to_use)
            model = genai.GenerativeModel('gemini-1.5-flash')
            prompt = f"""
            You are an expert academic advisor and product manager for university students.
            A student has pitched a Final Year Project idea in the domain of '{domain}'.
            Our initial Decision Tree ML model scored this idea a {score} out of 100 for innovation.
            
            Idea Description: 
            "{idea_text}"
            
            Please provide 3 to 4 very brief, bulleted, actionable suggestions on how they can improve the innovation, technical complexity, or market potential of this project. Be extremely concise. Do not include large introductory or concluding texts.
            """
            response = model.generate_content(prompt)
            return jsonify({'suggestions': response.text})
        except Exception as e:
            # Fallback to simulated if Gemini fails
            pass

    # Free Simulated AI Fallback exactly formatted like Gemini's output
    simulated_suggestions = f"""
*   **Integrate Advanced Analytics:** Try incorporating predictive ML models or deep data visualization to upgrade the functional depth of your {domain} application.
*   **Enhance System Scalability:** Consider deploying the project backend using Docker or cloud-native architecture (like AWS/GCP) to ensure robust handling of increased traffic.
*   **Bolster Security & Privacy:** Implement role-based access control, JWT authentication, and edge-case testing to ensure your project meets academic or enterprise security standards.
*   **Add Real-Time Capabilities:** Implementing WebSockets, GraphQL, or stream processing can make the system substantially more innovative and responsive for users.
    """
    return jsonify({'suggestions': simulated_suggestions.strip()})

@app.route('/suggest-folder', methods=['POST'])
def suggest_folder():
    data = request.json
    score = data.get('score', 0)
    num_files = data.get('num_files', 0)
    total_loc = data.get('total_loc', 0)
    technologies = data.get('technologies', [])
    api_key = data.get('api_key', None)
    
    tech_str = ", ".join(technologies) if technologies else "None detected"
    key_to_use = api_key or os.environ.get("GEMINI_API_KEY", None)
    
    if key_to_use:
        try:
            genai.configure(api_key=key_to_use)
            model = genai.GenerativeModel('gemini-1.5-flash')
            prompt = f"""
            You are a Senior Software Engineer acting as a mentor.
            A student has submitted a project codebase for evaluation.
            Our ML model scored this project's architecture/innovation {score} out of 100.
            
            Codebase Stats:
            - Files: {num_files}
            - Approx Lines of Code: {total_loc}
            - Technologies detected: {tech_str}
            
            Provide 3 to 4 very brief, bulleted, actionable architectural or code-quality suggestions to improve their project. Be extremely concise. Do not include large introductory or concluding texts. Focus on modern engineering practices or integrating better tools given their stack.
            """
            response = model.generate_content(prompt)
            return jsonify({'suggestions': response.text})
        except Exception as e:
            pass

    # Free Simulated AI Fallback
    fallback_tech = technologies[0] if technologies else "your tech stack"
    simulated_suggestions = f"""
*   **Establish CI/CD Pipelines:** Since your project uses {fallback_tech}, consider setting up automated testing and continuous integration (e.g. GitHub Actions) to improve deployment robustness.
*   **Code Modularization:** With {total_loc} lines of code spread across {num_files} files, refactoring into smaller, single-responsibility microservices or cleanly separated packages will drastically increase maintainability.
*   **Implement Containerization:** Ensure the `{tech_str}` backend is containerized with Docker, making the application cloud-ready and environment-agnostic.
*   **Augment Documentation:** Consider expanding your README with detailed API specifications and deploying auto-generated docs using tools native to your stack.
    """
    return jsonify({'suggestions': simulated_suggestions.strip()})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
