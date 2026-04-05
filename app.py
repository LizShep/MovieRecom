from flask import Flask, request, render_template
import requests
import pandas as pd
import pickle

app = Flask(__name__)

# Load saved models
movies = pickle.load(open('model.pkl', 'rb'))
similarity = pickle.load(open('similarity.pkl', 'rb'))

# Function to fetch movie poster from TMDB
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=390e76286265f7638bb6b19d86474639&language=en-US"
    data = requests.get(url).json()
    if data.get('poster_path'):
        return "https://image.tmdb.org/t/p/w500/" + data['poster_path']
    return "https://via.placeholder.com/500x750?text=No+Image"

# Function to get recommended movies
def get_recommendations(movie_title):
    # Normalize titles for safe lookup
    movies['title_normalized'] = movies['title'].str.strip().str.lower()
    idx = movies[movies['title_normalized'] == movie_title.lower()].index[0]

    # Compute similarity scores and get top 20
    sim_scores = list(enumerate(similarity[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:21]

    movie_indices = [i[0] for i in sim_scores]
    titles = movies['title'].iloc[movie_indices].tolist()
    posters = [fetch_poster(movies['id'].iloc[i]) for i in movie_indices]

    return list(zip(titles, posters))

# Home route
@app.route('/')
def home():
    return render_template('index.html')

# Recommendation route
@app.route('/recommend', methods=['POST'])
def recommend():
    movie_input = request.form.get('movie', '').strip()
    
    if not movie_input:
        return render_template('index.html', error="Please enter a movie title.")

    # Check if movie exists
    movies['title_normalized'] = movies['title'].str.strip().str.lower()
    if movie_input.lower() not in movies['title_normalized'].values:
        return render_template('index.html', error="Movie not found. Please try another title.")

    recommended_movies = get_recommendations(movie_input)
    return render_template('index.html', recommended_movies=recommended_movies)

if __name__ == '__main__':
    app.run(debug=True)