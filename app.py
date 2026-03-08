import streamlit as st
import pickle
import pandas as pd

movie_list = pickle.load(open('data\movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movie_list)

similarity = pickle.load(open('model\similarity_top10.pkl', 'rb'))



def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    recommended_indices = similarity[movie_index][:5]

    recommendations = []
    for i in recommended_indices: 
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
    recomend_movie = recommend(selected_movie )
    for i in recomend_movie:
        st.write(i)             
