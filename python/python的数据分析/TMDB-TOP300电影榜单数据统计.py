import pandas as pd
from pandas import Series
import matplotlib.pyplot as plt
from matplotlib.axes import Axes


def load_data(file_path: str) -> pd.DataFrame:
    """
    加载电影数据
    
    Args:
        file_path: 数据文件路径
        
    Returns:
        包含电影数据的DataFrame
    """
    dtype = {'年份': 'Int64'}
    usecols = ['电影名', '年份', '上映时间', '类型', '时长', '评分', '语言']
    data = pd.read_csv(file_path, usecols=usecols, dtype=dtype)
    return data


def preprocess_data(data: pd.DataFrame) -> pd.DataFrame:
    """
    数据预处理：处理缺失值和异常值
    
    Args:
        data: 原始数据
        
    Returns:
        处理后的DataFrame
    """
    # 处理年份缺失值，用上映时间的年份填充
    data['年份'] = data['年份'].fillna(data['上映时间'].str[:4])
    return data


def analyze_year_trend(data: pd.DataFrame) -> tuple:
    """
    分析每年电影数量变化趋势
    
    Args:
        data: 电影数据
        
    Returns:
        x轴(年份列表)和y轴(电影数量列表)
    """
    year_count = data.groupby('年份')['年份'].count()
    min_year = year_count.index.min()
    max_year = year_count.index.max()
    
    x = [i for i in range(min_year, max_year + 1)]
    y = [int(year_count.get(i, 0)) for i in x]
    
    return x, y


def analyze_language_distribution(data: pd.DataFrame) -> tuple:
    """
    分析不同语言电影的数量分布
    
    Args:
        data: 电影数据
        
    Returns:
        语言列表和对应的电影数量列表
    """
    lang_count = data.groupby('语言')['语言'].count().sort_values(ascending=False)
    x_lang = lang_count.index.tolist()
    y_language_count = lang_count.values.tolist()
    
    return x_lang, y_language_count


def analyze_type_distribution(data: pd.DataFrame) -> tuple:
    """
    分析不同类型电影的数量分布(处理多类型情况)
    
    Args:
        data: 电影数据
        
    Returns:
        类型列表和对应的电影数量列表
    """
    type_count = {}
    for types in data['类型'].str.split(','):
        for type_name in types:
            if type_name in type_count:
                type_count[type_name] += 1
            else:
                type_count[type_name] = 1
    
    # 按数量排序
    sorted_types = sorted(type_count.items(), key=lambda x: x[1], reverse=True)
    x_type = [item[0] for item in sorted_types]
    y_values = [item[1] for item in sorted_types]
    
    return x_type, y_values


def analyze_score_distribution(data: pd.DataFrame, threshold: float = 0.06) -> tuple:
    """
    分析评分分布，合并小比例数据
    
    Args:
        data: 电影数据
        threshold: 合并阈值(比例小于此值的合并到"其他")
        
    Returns:
        评分列表和对应的数量列表
    """
    score_count = data.groupby('评分')['评分'].count()
    total = score_count.sum()
    
    large_scores: Series = score_count.loc[score_count > total * threshold]
    small_scores: Series = score_count.loc[score_count <= total * threshold]
    
    if small_scores.shape[0] > 0:
        large_scores['其他'] = small_scores.sum()
    
    scores = large_scores.index.tolist()
    scores_values = large_scores.values.tolist()
    
    return scores, scores_values


def plot_year_trend(ax: Axes, x: list, y: list) -> None:
    """
    绘制每年电影数量变化折线图
    
    Args:
        ax: 绘图坐标轴
        x: 年份列表
        y: 电影数量列表
    """
    ax.plot(x, y, color='green')
    ax.set_title('每年电影数量变化折线图', fontsize=18)
    ax.set_xlabel('年份', fontsize=12)
    ax.set_ylabel('电影数量', fontsize=12)
    ax.set_xticks(x[::10])
    ax.set_yticks([i for i in range(0, 31, 3)])
    ax.grid(linestyle='--', alpha=0.5)


def plot_language_bar(ax: Axes, x: list, y: list) -> None:
    """
    绘制不同语言电影数量柱状图
    
    Args:
        ax: 绘图坐标轴
        x: 语言列表
        y: 电影数量列表
    """
    ax.bar(x, y, width=0.8, color='green')
    ax.set_title('不同语言电影数量', fontsize=18)
    ax.set_xlabel('语言', fontsize=16)
    ax.set_ylabel('电影数量', fontsize=16)
    ax.grid(linestyle='--', alpha=0.5)
    ax.tick_params(axis='x', rotation=45)


def plot_type_bar(ax: Axes, x: list, y: list) -> None:
    """
    绘制不同类型电影数量柱状图
    
    Args:
        ax: 绘图坐标轴
        x: 类型列表
        y: 电影数量列表
    """
    ax.bar(x, y, width=0.8, color='green')
    ax.set_title('不同类型电影数量', fontsize=18)
    ax.set_xlabel('类型', fontsize=16)
    ax.set_ylabel('电影数量', fontsize=16)
    ax.grid(linestyle='--', alpha=0.5)
    ax.tick_params(axis='x', rotation=45)


def plot_score_pie(ax: Axes, labels: list, values: list) -> None:
    """
    绘制电影评分占比饼图
    
    Args:
        ax: 绘图坐标轴
        labels: 评分标签列表
        values: 数量列表
    """
    ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=0)
    ax.set_title('电影评分占比', fontsize=18)
    ax.legend(loc='lower center', ncol=5, bbox_to_anchor=(0.5, -0.1))


def main():
    """
    主函数：执行完整的数据分析流程
    """
    # 设置中文显示
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 创建子图
    fig, axes = plt.subplots(nrows=2, ncols=2, figsize=(20, 12), dpi=100)
    fig.suptitle('TMBD-TOP300电影榜单分析', fontsize=24, x=0.5, y=0.95)
    fig.subplots_adjust(wspace=0.3, hspace=0.4)
    
    axes1: Axes = axes[0][0]
    axes2: Axes = axes[0][1]
    axes3: Axes = axes[1][0]
    axes4: Axes = axes[1][1]
    
    # 加载和预处理数据
    data = load_data('resources/movies.csv')
    data = preprocess_data(data)
    
    # 分析数据
    x_year, y_year = analyze_year_trend(data)
    x_lang, y_lang = analyze_language_distribution(data)
    x_type, y_type = analyze_type_distribution(data)
    scores, scores_values = analyze_score_distribution(data)
    
    # 绘制图表
    plot_year_trend(axes1, x_year, y_year)
    plot_language_bar(axes2, x_lang, y_lang)
    plot_type_bar(axes3, x_type, y_type)
    plot_score_pie(axes4, scores, scores_values)
    
    # 保存并显示图表
    plt.savefig('resources/TMBD-TOP300电影榜单分析图表.png', dpi=100, bbox_inches='tight')
    plt.show()
    
    print("分析完成！图表已保存到 resources/TMBD-TOP300电影榜单分析图表.png")


if __name__ == '__main__':
    main()