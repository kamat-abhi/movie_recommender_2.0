import streamlit as st
import pickle
import pandas as pd
import os
from dotenv import load_dotenv
import requests
load_dotenv()

API_TOKEN = os.getenv("API_KEY")

movie_list = pickle.load(open('data\movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movie_list)

similarity = pickle.load(open('model\similarity_top10.pkl', 'rb'))



def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    recommended_indices = similarity[movie_index][:5]

    recommendations = []
    recommend_movies_poster = []
    for i in recommended_indices:
        movie_id = movies.iloc[i].id  
        recommendations.append(movies.iloc[i].title)
        

    return recommendations      



st.title("🎬 Movie Recommender System")


st.write(
    "Welcome to the Movie Recommendation System! 🎥\n"
    "To get started, select a movie you like from the dropdown below.\n"
    "Based on your selection, we'll suggest similar movies you might enjoy.\n"
    "Just pick one and let us do the magic! ✨"
)

selected_movie = st.selectbox(
    'Select a movie to get recommendations:',
    movies['title'].values)

if st.button('Recommend'):
    names, posters = recommend(selected_movie)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.header(names[0])
        st.image(posters[0])
    with col2:
        st.header(names[1])
        st.image(posters[1])
    with col3:
        st.header(names[2])
        st.image(posters[2])
    with col4:
        st.header(names[3])
        st.image(posters[3])
    with col5:
        st.header(names[4])
        st.image(posters[4])               
