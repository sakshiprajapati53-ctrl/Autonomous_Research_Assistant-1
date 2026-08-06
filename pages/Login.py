import streamlit as st
from api import login

st.title("Login")
email = st.text_input("Email")
password = st.text_input("Password",type="password")

if st.button("Login"):
    response = login(email,password)

    if response.status_code == 200:
        st.success("Login Successful")
    else:
        st.error(response.json()["detail"])