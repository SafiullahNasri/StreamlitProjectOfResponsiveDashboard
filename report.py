# import streamlit as st
import plotly.express as px
import pandas as pd 
import os 
import streamlit as st
import warnings
warnings.filterwarnings("ignore")

# Page config
st.set_page_config(page_title="SuperStore!", page_icon="📊", layout="wide")

# Custom CSS
st.markdown("""
<style>
.main {
    background-color: #f5f7fa;
}
.title-box {
    background: linear-gradient(90deg, #4facfe, #00f2fe);
    padding: 20px;
    border-radius: 10px;
    text-align: center;
    color: white;
    font-size: 36px;
    font-weight: bold;
}
.section {
    background-color: white;
    padding: 15px;
    border-radius: 10px;
    margin-top: 10px;
    box-shadow: 0px 2px 10px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

# Title with styling
st.markdown('<div class="title-box">📊 Sample SuperStore EDA Dashboard</div>', unsafe_allow_html=True)

f1 = st.file_uploader("file_folder: Upload a file", type = (["csv", "xlsx", "txt", "xls"]))
if f1 is not None:
    filename = f1.name
    st.write(filename)
    df = pd.read_csv(filename, encoding="ISO-8859-1")

else:
    os.chdir(r"D:\str report")
    df = pd.read_csv("Superstore.csv", encoding= "ISO-8859-1")


col1, col2 = st.columns((2))
df['Order Date']  = pd.to_datetime(df["Order Date"])

startDate = pd.to_datetime(df["Order Date"]).min()
endtDate = pd.to_datetime(df["Order Date"]).max()

with col1:
    date1 = pd.to_datetime(st.date_input("Start Date", startDate))

with col2:
    date2 = pd.to_datetime(st.date_input("End Date", endtDate))

df = df[(df["Order Date"]>=date1) & (df["Order Date"]<=date2)].copy()


st.sidebar.header("Choose your filter")
Region = st.sidebar.multiselect("Pick you region", df['Region'].unique())


if not Region:
    df2 = df.copy()
else:
    df2 = df[df["Region"].isin(Region)]



# now create it for the stats
State = st.sidebar.multiselect("Pick your state ",df2["State"].unique())

if not State:
    df3 = df2.copy()
else:
    df3 = df2[df2["State"].isin(State)]


# create it for city 
City = st.sidebar.multiselect("Pic your city", df3["City"].unique())

# fitler the data based on the reason and city 
if not Region and not State and not City:
    filtered_df = df

elif not State and not City:
    filtered_df = df[df["Region"].isin(Region)]

elif not Region and not City:
    filtered_df = df[df["State"].isin(State)]

elif State and City:
    filtered_df = df3[
        (df3["State"].isin(State)) & 
        (df3["City"].isin(City))
    ]

elif Region and City:
    filtered_df = df3[
        (df3["Region"].isin(Region)) & 
        (df3["City"].isin(City))
    ]

elif Region and State:
    filtered_df = df3[
        (df3["Region"].isin(Region)) & 
        (df3["State"].isin(State))
    ]

elif City:
    filtered_df = df3[df3["City"].isin(City)]

else:
    filtered_df = df3[
        (df3["Region"].isin(Region)) & 
        (df3["State"].isin(State)) & 
        (df3["City"].isin(City))
    ]


category_df = filtered_df.groupby(by = ["Category"], as_index=False)["Sales"].sum()

with col1:
    st.subheader("Category wise Sales ")
    fig = px.bar(category_df, x = "Category", y= "Sales", text=['${:,.2f}'.format(x) for x in category_df["Sales"]],
                 template="seaborn")
    st.plotly_chart(fig, use_container_width=True,height=200)

with col2:
    st.subheader("Region wise Sales ")
    fig = px.pie(filtered_df, values="Sales", names ="Region", hole = 0.5)
    fig.update_traces(text = filtered_df["Region"], textposition = "outside")
    st.plotly_chart(fig, use_container_width=True)


    col1, col2 = st.columns(2)

    with col1:
        with st.expander("Category View Data"):
            st.write(category_df.style.background_gradient(cmap="Blues"))
            csv = category_df.to_csv(index=False).encode("utf-8")
            st.download_button("Downlaod Data", data= csv, file_name="Category.csv", mime="text/csv",
                               help = "Click here to download the data as csv file ")

    with col2:
        with st.expander("Region View Data"):
            Region = filtered_df.groupby(by = "Region", as_index=False)["Sales"].sum()
            st.write(Region.style.background_gradient(cmap="Oranges"))
            csv = Region.to_csv(index=False).encode("utf-8")
            st.download_button("Downlaod Data", data= csv, file_name="Region.csv", mime="text/csv",
                               help = "Click here to download the data as csv file ")



filtered_df["month_year"] = filtered_df["Order Date"].dt.to_period("M")
st.subheader("Time Series Analysis")

linechart  = pd.DataFrame(filtered_df.groupby(filtered_df["month_year"].dt.strftime("%Y : %b"))["Sales"].sum().reset_index())
fig2 = px.line(linechart, x = "month_year", y = "Sales", labels = {"Sales" : "Amount"}, height=500, width=1000,template="gridon")
st.plotly_chart(fig2, use_container_width=True)


with st.expander("View Data Of Time Series"):
            st.write(linechart.T.style.background_gradient(cmap="Blues"))
            csv = linechart.to_csv(index=False).encode("utf-8")
            st.download_button("Downlaod Data", data= csv, file_name="TimeSeries.csv", mime="text/csv",
                               help = "Click here to download the data as csv file ")
            
st.subheader("Hierarchical view of Sales using TreeMap")
fig3 = px.treemap(filtered_df, path = ["Region","Category","Sub-Category"], values = "Sales",hover_data = ["Sales"],
                  color = "Sub-Category")
fig3.update_layout(width = 800, height = 650)
st.plotly_chart(fig3, use_container_width=True)



chart1, chart2 = st.columns((2))

with chart1:
    st.subheader("Segment wise sales")
    fig = px.pie(filtered_df, values="Sales", names="Segment", template="plotly_dark")
    fig.update_traces(text=filtered_df["Segment"], textposition="inside")
    st.plotly_chart(fig, use_container_width=True)

with chart2:
    st.subheader("Category wise sales")
    fig = px.pie(filtered_df, values="Sales", names="Segment", template="gridon")
    fig.update_traces(text=filtered_df["Category"], textposition="inside")
    st.plotly_chart(fig, use_container_width=True)

import plotly.figure_factory as ff
st.subheader(":point_right: Month wise Sub-Category Sales Summary")
with st.expander("Summary_Table"):
    df_sample = df[0:5][["Region","State","City","Category","Sales","Profit","Quantity"]]
    fig = ff.create_table(df_sample, colorscale = "Cividis")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("Month wise sub-Category Table")
    filtered_df["month"] = filtered_df["Order Date"].dt.month_name()
    sub_category_Year = pd.pivot_table(data = filtered_df, values = "Sales", index = ["Sub-Category"],columns = "month")
    st.write(sub_category_Year.style.background_gradient(cmap="Blues"))


# Scatter Plot
data1 = px.scatter(
    filtered_df,
    x="Sales",
    y="Profit",
    size="Quantity",
    title="Relationship between Sales and Profits using Scatter Plot."
)

# Proper layout update
data1.update_layout(
    title=dict(font=dict(size=20)),
    xaxis=dict(title="Sales", title_font=dict(size=19)),
    yaxis=dict(title="Profit", title_font=dict(size=19))
)

st.plotly_chart(data1, use_container_width=True)

# View Data
with st.expander("View Data"):
    st.write(
        filtered_df.iloc[:500, 1:20:2]
        .style.background_gradient(cmap="Oranges")
    )

# Download Dataset
csv = df.to_csv(index=False).encode("utf-8")
st.download_button(
    'Download Data',
    data=csv,
    file_name="Data.csv",
    mime="text/csv"
)