import streamlit as st
import pandas as pd
import random

# --- 1. データの読み込み ---
@st.cache_data
def load_data():
    df = pd.read_csv("pokemon.csv")
    return df

# --- 2. 状態の初期化と管理 ---
def init_game():
    """ゲーム開始時の初期化"""
    st.session_state.score = 0
    st.session_state.q_num = 1
    st.session_state.page = 'quiz'
    set_new_question()

def set_new_question():
    """新しい問題をセットする"""
    df = st.session_state.df
    correct_idx = random.randint(0, len(df) - 1)
    correct_pokemon = df.iloc[correct_idx]
    
    wrong_indices = random.sample(
        [i for i in range(len(df)) if i != correct_idx], 3
    )
    wrong_pokemon_names = df.iloc[wrong_indices]['ポケモン'].tolist()
    
    choices = wrong_pokemon_names + [correct_pokemon['ポケモン']]
    random.shuffle(choices)
    
    st.session_state.correct_pokemon = correct_pokemon
    st.session_state.choices = choices
    st.session_state.answered = False
    st.session_state.is_correct = False
    st.session_state.selected_temp = None # ← 選択中の一時保存用

# --- 3. 各画面の描画関数 ---

def show_title():
    """タイトル画面"""
    st.write("") # 上部の余白
    st.write("")
    st.markdown("<h1 style='text-align: center;'>種族値クイズ</h1>", unsafe_allow_html=True)
    st.write("")
    st.write("")
    
    # 中央にボタンを配置するためにカラムで挟む
    col1, col2, col3 = st.columns([3, 4, 3])
    with col2:
        if st.button("はじめる", use_container_width=True):
            init_game()
            st.rerun()

def show_quiz():
    """クイズ画面"""
    p = st.session_state.correct_pokemon
    
    st.subheader(f"問{st.session_state.q_num}. 誰の種族値？")
    st.write("---")

    # --- 種族値のバー表示 (HTML/CSS) ---
    stats = [
        ("H", p['HP']),
        ("A", p['攻撃']),
        ("B", p['防御']),
        ("C", p['特攻']),
        ("D", p['特防']),
        ("S", p['素早'])
    ]
    
    html_bars = ""
    for label, val in stats:
        percent = min(val / 255.0 * 100, 100)
        html_bars += f"""
        <div style="display: flex; align-items: center; margin-bottom: 12px;">
            <div style="width: 25px; font-weight: bold; font-family: monospace; text-align: left;">{label}</div>
            <div style="width: 40px; text-align: right; font-family: monospace; margin-right: 15px;">{val}</div>
            <div style="flex-grow: 1; background-color: rgba(128, 128, 128, 0.2); border-radius: 8px; height: 16px; overflow: hidden;">
                <div style="width: {percent}%; background-color: #ff4b4b; height: 100%; border-radius: 8px;"></div>
            </div>
        </div>
        """
    
    st.markdown(html_bars, unsafe_allow_html=True)
    st.write("---")

    # --- 選択肢と回答処理 ---
    if not st.session_state.answered:
        
        st.write("") # 少し余白
        
        # 画面中央に配置するため、左右にダミーカラムを置く
        col_left, col_center, col_right = st.columns([1, 4, 1])
        
        with col_center:
            for choice in st.session_state.choices:
                # 現在選択されているかどうかでボタンのタイプを変える
                is_selected = (st.session_state.selected_temp == choice)
                # primaryにすると色が濃く（テーマカラーに）なる
                btn_type = "primary" if is_selected else "secondary"
                
                if st.button(choice, use_container_width=True, type=btn_type):
                    st.session_state.selected_temp = choice
                    st.rerun() # 選択状態を反映させるために再描画
        
        st.write("") # 少し余白
        
        # 決定ボタンを右詰めで配置
        col1, col2, col3 = st.columns([6, 2, 2])
        with col3:
            # 選択されていない場合は決定ボタンを無効化（押せなくする）
            is_disabled = (st.session_state.selected_temp is None)
            
            if st.button("決定", use_container_width=True, disabled=is_disabled):
                st.session_state.selected = st.session_state.selected_temp
                st.session_state.answered = True
                
                if st.session_state.selected == st.session_state.correct_pokemon['ポケモン']:
                    st.session_state.is_correct = True
                    st.session_state.score += 1
                else:
                    st.session_state.is_correct = False
                st.rerun()

    else:
        # 回答後
        correct_name = st.session_state.correct_pokemon['ポケモン']
        
        if st.session_state.is_correct:
            st.success(f"正解！ {correct_name} です！")
            col1, col2, col3 = st.columns([6, 2, 2])
            with col3:
                if st.button("次の問題へ", use_container_width=True):
                    st.session_state.q_num += 1
                    set_new_question()
                    st.rerun()
        else:
            st.error(f"残念！正解は {correct_name} でした...")
            col1, col2, col3 = st.columns([6, 2, 2])
            with col3:
                if st.button("結果を見る", use_container_width=True):
                    st.session_state.page = 'result'
                    st.rerun()

def show_result():
    """リザルト画面"""
    st.write("")
    st.markdown("<h2 style='text-align: center;'>連続正解記録</h2>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align: center; color: #ff4b4b; font-size: 4rem;'>{st.session_state.score} 問</h1>", unsafe_allow_html=True)
    st.write("")
    st.write("")
    
    # 中央にボタンを配置
    col1, col2, col3 = st.columns([3, 4, 3])
    with col2:
        if st.button("リトライ", use_container_width=True):
            st.session_state.page = 'title'
            st.rerun()

# --- 4. メイン処理（画面ルーティング） ---
def main():
    if 'df' not in st.session_state:
        try:
            st.session_state.df = load_data()
        except FileNotFoundError:
            st.error("pokemon.csv が見つかりません。同じディレクトリに配置してください。")
            return

    if 'page' not in st.session_state:
        st.session_state.page = 'title'

    if st.session_state.page == 'title':
        show_title()
    elif st.session_state.page == 'quiz':
        show_quiz()
    elif st.session_state.page == 'result':
        show_result()

if __name__ == "__main__":
    main()