import nltk
import json
import random
import numpy as np
import pandas as pd
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download necessary NLTK data
nltk.download('punkt', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('punkt_tab', quiet=True)

class ChatbotEngine:
    def __init__(self, intents_path):
        with open(intents_path, 'r') as f:
            self.intents = json.load(f)
        
        self.lemmatizer = WordNetLemmatizer()
        self.vectorizer = TfidfVectorizer(tokenizer=self.tokenize_and_lemmatize, token_pattern=None)
        self.prepare_data()

    def tokenize_and_lemmatize(self, text):
        tokens = nltk.word_tokenize(text.lower())
        return [self.lemmatizer.lemmatize(token) for token in tokens]

    def prepare_data(self):
        self.patterns = []
        self.tags = []
        self.responses = {}

        for intent in self.intents['intents']:
            for pattern in intent['patterns']:
                self.patterns.append(pattern)
                self.tags.append(intent['tag'])
            self.responses[intent['tag']] = intent['responses']

        if not self.patterns:
            # Fallback if no patterns
            self.train_matrix = None
            return

        self.train_matrix = self.vectorizer.fit_transform(self.patterns)

    def get_response(self, user_input):
        if not self.patterns:
            return "I'm sorry, I'm not configured properly yet."

        user_vector = self.vectorizer.transform([user_input])
        similarities = cosine_similarity(user_vector, self.train_matrix)
        
        max_similarity_index = np.argmax(similarities)
        max_similarity = similarities[0][max_similarity_index]

        if max_similarity < 0.2: # Threshold for "no match"
            no_match_intent = next((i for i in self.intents['intents'] if i['tag'] == 'no_match'), None)
            if no_match_intent:
                return random.choice(no_match_intent['responses'])
            return "I'm not sure I understand. Could you try again?"

        tag = self.tags[max_similarity_index]
        return random.choice(self.responses[tag])

if __name__ == "__main__":
    # Test the engine
    engine = ChatbotEngine('intents.json')
    print("Chatbot is ready! (Type 'quit' to exit)")
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'quit':
            break
        response = engine.get_response(user_input)
        print(f"Bot: {response}")
