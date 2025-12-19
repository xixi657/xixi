import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# 设置页面标题和布局
st.set_page_config(
    page_title="数字化转型指数分析平台",
    page_icon="📊",
    layout="wide"
)

# 添加应用标题
st.title("📊 数字化转型指数分析平台")

# 加载数据
@st.cache_data
def load_data():
    """加载合并后的数据"""
    current_dir = os.getcwd()
    merged_file_path = os.path.join(current_dir, '合并后的数据.xlsx')
    df = pd.read_excel(merged_file_path)
    return df

# 清理数据
@st.cache_data
def clean_data(df):
    """清理数据，确保行业名称是字符串类型且不包含空值"""
    # 先过滤掉实际的NaN值
    df = df.dropna(subset=['行业名称'])
    
    # 将行业名称转换为字符串类型
    df['行业名称'] = df['行业名称'].astype(str)
    
    return df

# 数据加载状态
with st.spinner('正在加载数据...'):
    df_raw = load_data()
    df = clean_data(df_raw)

# 显示数据基本信息
st.subheader("数据概览")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("总记录数", df.shape[0])
with col2:
    st.metric("企业数量", df['企业名称'].nunique())
with col3:
    st.metric("年份范围", f"{df['年份'].min()} - {df['年份'].max()}")
with col4:
    st.metric("行业数量", df['行业名称'].nunique())

# 数据筛选区域
st.subheader("数据筛选")
col1, col2, col3 = st.columns(3)

# 年份筛选
with col1:
    years = st.multiselect(
        "选择年份",
        options=sorted(df['年份'].unique()),
        default=sorted(df['年份'].unique())[-10:]
    )

# 行业筛选
with col2:
    industries = st.multiselect(
        "选择行业",
        options=sorted(df['行业名称'].unique()),
        default=[]
    )

# 企业筛选
with col3:
    companies = st.multiselect(
        "选择企业",
        options=sorted(df['企业名称'].unique()),
        default=[]
    )

# 应用筛选条件
df_filtered = df.copy()
if years:
    df_filtered = df_filtered[df_filtered['年份'].isin(years)]
if industries:
    df_filtered = df_filtered[df_filtered['行业名称'].isin(industries)]
if companies:
    df_filtered = df_filtered[df_filtered['企业名称'].isin(companies)]

# 显示筛选后的数据
st.subheader("筛选后的数据")
st.dataframe(df_filtered, use_container_width=True, height=400)

# 数据可视化区域
st.subheader("数据分析与可视化")

# 1. 数字化转型指数趋势
st.write("### 数字化转型指数趋势")
if df_filtered.shape[0] > 0:
    # 准备数据
    if companies:
        # 显示多个企业的对比
        chart_data = df_filtered
        title = '企业数字化转型指数年度趋势'
        x_col = '年份'
        y_col = '数字化转型指数'
        color_col = '企业名称'
        y_label = '数字化转型指数'
        color_label = '企业'
    elif industries:
        # 显示多个行业的对比
        chart_data = df_filtered.groupby(['年份', '行业名称'])['数字化转型指数'].mean().reset_index()
        title = '行业数字化转型指数年度趋势'
        x_col = '年份'
        y_col = '数字化转型指数'
        color_col = '行业名称'
        y_label = '平均数字化转型指数'
        color_label = '行业'
    else:
        # 显示整体趋势
        chart_data = df_filtered.groupby('年份')['数字化转型指数'].mean().reset_index()
        title = '整体数字化转型指数年度趋势'
        x_col = '年份'
        y_col = '数字化转型指数'
        color_col = None
        y_label = '平均数字化转型指数'
        color_label = None
    
    # 创建折线图
    if color_col:
        # 多系列图表
        fig_trend = px.line(chart_data, 
                           x=x_col, 
                           y=y_col, 
                           color=color_col,
                           title=title,
                           labels={x_col:'年份', y_col:y_label, color_col:color_label},
                           markers=True,  # 添加数据点标记
                           symbol=color_col  # 为不同系列使用不同符号
                          )
        
        # 为每个系列设置线条样式
        for i, trace in enumerate(fig_trend.data):
            # 设置线条宽度和颜色
            fig_trend.data[i].update(line=dict(width=2))
            # 设置标记大小和样式
            fig_trend.data[i].update(marker=dict(size=6, symbol='circle'))
    else:
        # 单系列图表
        fig_trend = px.line(chart_data, 
                           x=x_col, 
                           y=y_col,
                           title=title,
                           labels={x_col:'年份', y_col:y_label},
                           markers=True  # 添加数据点标记
                          )
        
        # 设置线条样式
        fig_trend.data[0].update(line=dict(width=2, color='#1f77b4'))
        # 设置标记样式
        fig_trend.data[0].update(marker=dict(size=8, symbol='circle', color='#1f77b4'))
    
    # 优化X轴刻度
    all_years = sorted(df_filtered['年份'].unique())
    fig_trend.update_xaxes(
        tickmode='array',
        tickvals=all_years,
        ticktext=all_years,
        tickangle=45,
        showgrid=True,
        gridwidth=1,
        gridcolor='lightgray'
    )
    
    # 优化Y轴
    fig_trend.update_yaxes(
        showgrid=True,
        gridwidth=1,
        gridcolor='lightgray',
        dtick=1  # 设置Y轴刻度间隔
    )
    
    # 添加特殊年份标记（示例：2017年）
    if 2017 in all_years and color_col is None:
        # 单系列时添加特殊标记
        y_value = chart_data[chart_data['年份'] == 2017][y_col].values[0]
        fig_trend.add_trace(go.Scatter(
            x=[2017],
            y=[y_value],
            mode='markers',
            marker=dict(size=12, symbol='star', color='#ff7f0e'),
            name='2017年'
        ))
    
    # 设置图例位置和样式
    if color_col:
        fig_trend.update_layout(
            legend=dict(
                x=0.02,
                y=0.98,
                bgcolor='rgba(255, 255, 255, 0.8)',
                bordercolor='rgba(0, 0, 0, 0.2)',
                borderwidth=1
            )
        )
    
    # 设置图表大小
    fig_trend.update_layout(
        width=1000,
        height=600,
        margin=dict(l=50, r=50, t=80, b=100)
    )
    
    st.plotly_chart(fig_trend, use_container_width=True)

# 2. 行业平均数字化转型指数
st.write("### 行业平均数字化转型指数")
if df_filtered.shape[0] > 0:
    industry_avg = df_filtered.groupby('行业名称')['数字化转型指数'].mean().sort_values(ascending=False).reset_index()
    fig_industry = px.bar(industry_avg, x='行业名称', y='数字化转型指数',
                         title='各行业平均数字化转型指数',
                         labels={'行业名称':'行业', '数字化转型指数':'平均数字化转型指数'})
    fig_industry.update_layout(xaxis={'categoryorder':'total descending'})
    st.plotly_chart(fig_industry, use_container_width=True)

# 3. 企业数字化转型指数排名（按最新年份）
st.write("### 企业数字化转型指数排名")
if df_filtered.shape[0] > 0:
    latest_year = df_filtered['年份'].max()
    latest_data = df_filtered[df_filtered['年份'] == latest_year]
    top_companies = latest_data.nlargest(20, '数字化转型指数')
    fig_top = px.bar(top_companies, x='企业名称', y='数字化转型指数',
                    title=f'{latest_year}年数字化转型指数前20企业',
                    labels={'企业名称':'企业', '数字化转型指数':'数字化转型指数'})
    fig_top.update_layout(xaxis={'categoryorder':'total descending'})
    st.plotly_chart(fig_top, use_container_width=True)

# 4. 数字化转型指数分布
st.write("### 数字化转型指数分布")
if df_filtered.shape[0] > 0:
    fig_dist = px.histogram(df_filtered, x='数字化转型指数', nbins=20,
                          title='数字化转型指数分布',
                          labels={'数字化转型指数':'数字化转型指数', 'count':'企业数量'})
    st.plotly_chart(fig_dist, use_container_width=True)

# 数据导出功能
st.subheader("数据导出")
col1, col2 = st.columns(2)

with col1:
    # 导出为Excel
    excel_data = df_filtered.to_excel(index=False)
    st.download_button(
        label="📥 导出为Excel",
        data=excel_data,
        file_name="筛选后的数据.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

with col2:
    # 导出为CSV
    csv_data = df_filtered.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        label="📥 导出为CSV",
        data=csv_data,
        file_name="筛选后的数据.csv",
        mime="text/csv"
    )

# 显示已生成的图表
st.subheader("已生成的图表")
visualization_dir = "可视化结果"
if os.path.exists(visualization_dir):
    files = [f for f in os.listdir(visualization_dir) if f.endswith('.png')]
    if files:
        selected_file = st.selectbox("选择要查看的图表", files)
        file_path = os.path.join(visualization_dir, selected_file)
        st.image(file_path, caption=selected_file, use_column_width=True)
    else:
        st.info("可视化结果文件夹中没有PNG图表文件")
else:
    st.info("可视化结果文件夹不存在")

# 添加页脚
st.markdown("---")
st.markdown("© 2024 数字化转型指数分析平台 - 数据来源于合并后的企业数字化转型指数数据")