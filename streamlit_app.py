# Import python packages
import pandas as pd
import requests
import streamlit as st
from snowflake.snowpark.functions import col
# Write directly to the app
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")
st.write("Choose the fruits you want in your custom Smoothie!")
name_on_order = st.text_input("Name on Smoothie:")
st.write("The name on your Smoothie will be:", name_on_order)
session = st.connection("snowflake").session()
my_dataframe = session.table("smoothies.public.fruit_options").select(
    col("FRUIT_NAME"), col("SEARCH_ON")
)
pd_df: pd.DataFrame = my_dataframe.to_pandas()
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:", pd_df["FRUIT_NAME"], max_selections=5
)
if ingredients_list:
    ingredients_string = ""
    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + " "
        search_on = pd_df.loc[pd_df["FRUIT_NAME"] == fruit_chosen, "SEARCH_ON"].iloc[0]
        st.write(f"The search value for {fruit_chosen} is {search_on}.")
        st.subheader(f"{fruit_chosen} Nutrition Information")
        try:
            smoothiefroot_response = requests.get(
                f"https://my.smoothiefroot.com/api/fruit/{fruit_chosen}", timeout=15
            )
            if smoothiefroot_response.status_code == 404:
                st.info("Nutrition information is unavailable for this fruit.")
                continue
            smoothiefroot_response.raise_for_status()
            nutrition_data = smoothiefroot_response.json()
        except requests.RequestException:
            st.warning("Nutrition information could not be loaded for this fruit.")
            continue
        if "error" in nutrition_data:
            st.info("Nutrition information is unavailable for this fruit.")
        else:
            sf_df = st.dataframe(data=nutrition_data, width="stretch")
    # st.write(ingredients_string)
    my_insert_stmt = """
        INSERT INTO SMOOTHIES.PUBLIC.ORDERS (INGREDIENTS, NAME_ON_ORDER)
        VALUES (?, ?)
    """
    time_to_insert = st.button("Submit Order")
    if time_to_insert:
        session.sql(my_insert_stmt, params=[ingredients_string, name_on_order]).collect()
        st.success('Your Smoothie is ordered!', icon="✅")
