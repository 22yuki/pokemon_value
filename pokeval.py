import streamlit as st
import pandas as pd
import random

# --- 0. ページ設定とカスタムCSS ---
st.set_page_config(page_title="種族値クイズ", layout="centered")

def apply_custom_css():
    st.markdown("""
    <style>
        /* 画面上部の余白設定 */
        .block-container {
            padding-top: 3rem !important;
            padding-bottom: 1rem !important;
            max-width: 600px !important;
        }
        /* Streamlitの右上のメニュー（Deployボタンなど）を非表示にして画面を広く使う */
        header {
            visibility: hidden;
        }
        /* ボタン同士の隙間は狭く保つ（選択肢同士が離れすぎないように） */
        div[data-testid="stVerticalBlock"] {
            gap: 0.3rem !important;
        }
        button {
            min-height: 2.5rem !important;
        }
    </style>
    """, unsafe_allow_html=True)

# --- 1. データの読み込み ---
@st.cache_data
def load_data():
    df = pd.read_csv("pokemon.csv")
    return df

# --- 2. 状態の初期化と管理 ---
def init_game():
    st.session_state.score = 0
    st.session_state.q_num = 1
    st.session_state.page = 'quiz'
    set_new_question()

def set_new_question():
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
    st.session_state.selected_temp = None

# --- 3. 各画面の描画関数 ---

def show_title():
    st.markdown("<h1 style='text-align: center; margin-top: 2rem; margin-bottom: 2rem;'>種族値クイズ</h1>", unsafe_allow_html=True)
    if st.button("はじめる", use_container_width=True, type="primary"):
        init_game()
        st.rerun()

def show_quiz():
    p = st.session_state.correct_pokemon
    
    st.markdown(f"<h3 style='margin-bottom: 0; padding-bottom: 0; margin-top: 0;'>問{st.session_state.q_num}. 誰の種族値？</h3>", unsafe_allow_html=True)
    
    # ★ 変更点1: 問題文と種族値の間の余白を広げる (margin-bottom を 1.5rem に)
    st.markdown("<hr style='margin: 0.5rem 0 1.5rem 0;'>", unsafe_allow_html=True)

    # --- 種族値のバー表示 ---
    stats = [
        ("H", p['HP']), ("A", p['攻撃']), ("B", p['防御']),
        ("C", p['特攻']), ("D", p['特防']), ("S", p['素早'])
    ]
    
    html_bars = ""
    for label, val in stats:
        percent = min(val / 255.0 * 100, 100)
        html_bars += f"""
        <div style="display: flex; align-items: center; margin-bottom: 4px;">
            <div style="width: 25px; font-weight: bold; font-family: monospace; text-align: left;">{label}</div>
            <div style="width: 35px; text-align: right; font-family: monospace; margin-right: 10px;">{val}</div>
            <div style="flex-grow: 1; background-color: rgba(128, 128, 128, 0.2); border-radius: 6px; height: 12px; overflow: hidden;">
                <div style="width: {percent}%; background-color: #ff4b4b; height: 100%; border-radius: 6px;"></div>
            </div>
        </div>
        """
    
    st.markdown(html_bars, unsafe_allow_html=True)
    
    # ★ 変更点2: 種族値と選択肢の間の余白を広げる (marginの上下を 1.5rem に)
    st.markdown("<hr style='margin: 1.5rem 0 1.5rem 0;'>", unsafe_allow_html=True)

    # --- 選択肢と回答処理 ---
    if not st.session_state.answered:
        for choice in st.session_state.choices:
            is_selected = (st.session_state.selected_temp == choice)
            btn_type = "primary" if is_selected else "secondary"
            
            if st.button(choice, use_container_width=True, type=btn_type):
                st.session_state.selected_temp = choice
                st.rerun()
        
        # ★ 変更点3: 選択肢と決定ボタンの間の余白を広げる (margin-top を 1.5rem に)
        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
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
        # 回答後（リザルトへの遷移）
        correct_name = st.session_state.correct_pokemon['ポケモン']
        
        # 結果表示の際にも決定ボタンと同じ位置に少し空白を開ける
        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
        
        if st.session_state.is_correct:
            st.success(f"正解！ {correct_name} です！")
            if st.button("次の問題へ", use_container_width=True, type="primary"):
                st.session_state.q_num += 1
                set_new_question()
                st.rerun()
        else:
            st.error(f"残念！正解は {correct_name} でした...")
            if st.button("結果を見る", use_container_width=True, type="primary"):
                st.session_state.page = 'result'
                st.rerun()

def show_result():
    st.markdown("<h2 style='text-align: center; margin-top: 2rem;'>連続正解記録</h2>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align: center; color: #ff4b4b; font-size: 4rem; margin-bottom: 2rem;'>{st.session_state.score} 問</h1>", unsafe_allow_html=True)
    if st.button("リトライ", use_container_width=True, type="primary"):
        st.session_state.page = 'title'
        st.rerun()

# --- 4. メイン処理（画面ルーティング） ---
def main():
    apply_custom_css()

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