from flask import Flask, render_template, request, jsonify
from nlp_engine import ChatbotEngine
import os

app = Flask(__name__)

# Initialize the chatbot engine
engine = ChatbotEngine('intents.json')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'response': 'No message received'}), 400
    
    response = engine.get_response(user_message)
    return jsonify({'response': response})

if __name__ == '__main__':
    # Ensure templates and static folders exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
    if not os.path.exists('static'):
        os.makedirs('static')
        
    app.run(debug=True, port=5000)
