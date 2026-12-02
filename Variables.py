import streamlit as st

st.title("My App")
name = st.text_input("Enter your name:")

if name:
    st.write(f"Hello, {name}!")
    st.write("Welcome to my app. Here you can explore various features and functionalities.")


