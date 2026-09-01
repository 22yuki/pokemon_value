import streamlit as st
import pandas as pd
import random

# --- 0. ページ設定とカスタムCSS ---
st.set_page_config(page_title="ポケモンの問題", layout="centered")

def apply_custom_css():
    st.markdown("""
    <style>
        .block-container {
            padding-top: 3rem !important;
            padding-bottom: 1rem !important;
            max-width: 600px !important;
        }
        header {
            visibility: hidden;
        }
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
    df_cha = pd.read_csv("pokelist_cha.csv")
    df_all = pd.read_csv("pokelist_all.csv")
    return df_cha, df_all

# --- 2. 状態の初期化と管理 ---
def init_game(mode, pool):
    st.session_state.mode = mode        # "20_questions" または "endless"
    st.session_state.pool = pool        # "cha" または "all"
    
    # 対象のデータフレームを選択
    if pool == "cha":
        st.session_state.current_df = st.session_state.df_cha
    else:
        st.session_state.current_df = st.session_state.df_all

    st.session_state.score = 0
    st.session_state.q_num = 1
    st.session_state.page = 'quiz'
    set_new_question()

def set_new_question():
    df = st.session_state.current_df
    correct_idx = random.randint(0, len(df) - 1)
    correct_pokemon = df.iloc[correct_idx]
    
    # 異なるポケモン名からランダムに3つ不正解の選択肢を作る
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


# --- 3. ウィンドウ（ダイアログ）の定義 ---
@st.dialog("お知らせ")
def show_coming_soon():
    st.markdown("<p style='text-align: center; margin-bottom: 2rem;'>実装まで待ってね</p>", unsafe_allow_html=True)
    if st.button("閉じる", use_container_width=True):
        st.rerun()


# --- 4. 各画面の描画関数 ---

def show_title():
    """画面1: タイトル画面"""
    st.markdown("<h1 style='text-align: center; margin-top: 2rem; margin-bottom: 2rem;'>ポケモンの問題</h1>", unsafe_allow_html=True)
    
    if st.button("種族値クイズ", use_container_width=True, type="primary"):
        st.session_state.page = 'mode_select'
        st.rerun()
        
    st.markdown("<div style='margin-top: 1.0rem;'></div>", unsafe_allow_html=True)
    
    if st.button("弱点クイズ (Coming Soon)", use_container_width=True):
        show_coming_soon()

def show_mode_select():
    """画面2: クイズモード選択画面"""
    st.markdown("<h1 style='text-align: center; margin-top: 1.5rem; margin-bottom: 1.5rem;'>種族値クイズ</h1>", unsafe_allow_html=True)
    
    # 見出し下のマージンを 0.8rem に調整
    st.markdown("<p style='font-weight: bold; margin-bottom: 0.8rem;'>【チャンピオンズ内定のみ】</p>", unsafe_allow_html=True)
    if st.button("20問（チャンピオンズ内定のみ）", use_container_width=True, type="primary"):
        init_game(mode="20_questions", pool="cha")
        st.rerun()
        
    if st.button("エンドレス（チャンピオンズ内定のみ）", use_container_width=True):
        init_game(mode="endless", pool="cha")
        st.rerun()

    st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)

    # 見出し下のマージンを 0.8rem に調整
    st.markdown("<p style='font-weight: bold; margin-bottom: 0.8rem;'>【すべてのポケモン】</p>", unsafe_allow_html=True)
    if st.button("20問（すべてのポケモン）", use_container_width=True, type="primary"):
        init_game(mode="20_questions", pool="all")
        st.rerun()
        
    if st.button("エンドレス（すべてのポケモン）", use_container_width=True):
        init_game(mode="endless", pool="all")
        st.rerun()
        
    # 空白をあけて配置
    st.markdown("<div style='margin-top: 2.5rem;'></div>", unsafe_allow_html=True)
    
    if st.button("タイトルに戻る", use_container_width=True, key="back_to_title_mode"):
        st.session_state.page = 'title'
        st.rerun()

def show_quiz():
    """画面3: クイズ画面"""
    p = st.session_state.correct_pokemon
    
    # モードと対象範囲の表示テキスト
    mode_text = "20問" if st.session_state.mode == "20_questions" else "エンドレス"
    pool_text = "チャンピオンズ内定" if st.session_state.pool == "cha" else "全ポケモン"
    st.markdown(f"<div style='font-size: 0.85rem; color: gray; margin-bottom: 0.5rem;'>{mode_text}（{pool_text}）</div>", unsafe_allow_html=True)
    
    st.markdown(f"<h3 style='margin-bottom: 0; padding-bottom: 0; margin-top: 0;'>問{st.session_state.q_num}. 誰の種族値？</h3>", unsafe_allow_html=True)
    st.markdown("<hr style='margin: 0.5rem 0 1.5rem 0;'>", unsafe_allow_html=True)

    # --- CSVの日本語列名に対応 ---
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
    
    # CSVの「合計」を表示
    total_val = p['合計']
    st.markdown(f"<div style='text-align: right; font-family: monospace; font-size: 0.9rem; margin-top: 6px; font-weight: bold;'>合計種族値：{total_val}</div>", unsafe_allow_html=True)
    
    st.markdown("<hr style='margin: 1.0rem 0 1.5rem 0;'>", unsafe_allow_html=True)

    # --- 選択肢と回答処理 ---
    if not st.session_state.answered:
        for choice in st.session_state.choices:
            is_selected = (st.session_state.selected_temp == choice)
            btn_type = "primary" if is_selected else "secondary"
            
            if st.button(choice, use_container_width=True, type=btn_type):
                st.session_state.selected_temp = choice
                st.rerun()
        
        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
        is_disabled = (st.session_state.selected_temp is None)
        
        if st.button("決定", use_container_width=True, disabled=is_disabled):
            st.session_state.selected = st.session_state.selected_temp
            st.session_state.answered = True
            
            # 正誤判定
            if st.session_state.selected == p['ポケモン']:
                st.session_state.is_correct = True
                st.session_state.score += 1
            else:
                st.session_state.is_correct = False
            st.rerun()

    else:
        # 回答後
        correct_name = p['ポケモン']
        st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
        
        if st.session_state.is_correct:
            st.success(f"正解！ {correct_name} です！")
        else:
            st.error(f"残念！正解は {correct_name} でした...")
            
        # モードによる分岐ロジック
        if st.session_state.mode == "endless" and not st.session_state.is_correct:
            if st.button("結果を見る", use_container_width=True, type="primary"):
                st.session_state.page = 'result'
                st.rerun()
        else:
            if st.session_state.mode == "20_questions" and st.session_state.q_num >= 20:
                if st.button("結果を見る", use_container_width=True, type="primary"):
                    st.session_state.page = 'result'
                    st.rerun()
            else:
                if st.button("次の問題へ", use_container_width=True, type="primary"):
                    st.session_state.q_num += 1
                    set_new_question()
                    st.rerun()

    # --- 常に1行開けて最下部に表示する「タイトルに戻る」ボタン ---
    st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
    if st.button("タイトルに戻る", use_container_width=True, key="back_to_title_quiz"):
        st.session_state.page = 'title'
        st.rerun()


def show_result():
    """画面4: リザルト画面"""
    st.markdown("<h2 style='text-align: center; margin-top: 2rem;'>結果発表</h2>", unsafe_allow_html=True)
    
    if st.session_state.mode == "endless":
        st.markdown("<p style='text-align: center;'>連続正解記録</p>", unsafe_allow_html=True)
        st.markdown(f"<h1 style='text-align: center; color: #ff4b4b; font-size: 4rem; margin-bottom: 2rem;'>{st.session_state.score} 問</h1>", unsafe_allow_html=True)
    else:
        # 20問モードの結果
        st.markdown("<p style='text-align: center;'>正答数</p>", unsafe_allow_html=True)
        st.markdown(f"<h1 style='text-align: center; color: #ff4b4b; font-size: 3.5rem;'>{st.session_state.score} / 20 問</h1>", unsafe_allow_html=True)
        
        # 正答率の計算と表示
        accuracy = (st.session_state.score / 20) * 100
        st.markdown(f"<h3 style='text-align: center; margin-bottom: 2rem;'>正答率: {accuracy:.1f} %</h3>", unsafe_allow_html=True)

    # リトライとタイトルへ戻るボタン
    if st.button("もう一度遊ぶ", use_container_width=True, type="primary"):
        init_game(st.session_state.mode, st.session_state.pool)
        st.rerun()
        
    st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
        
    if st.button("タイトルに戻る", use_container_width=True, key="back_to_title_result"):
        st.session_state.page = 'title'
        st.rerun()


# --- 5. メイン処理（画面ルーティング） ---
def main():
    apply_custom_css()

    if 'df_cha' not in st.session_state or 'df_all' not in st.session_state:
        try:
            df_cha, df_all = load_data()
            st.session_state.df_cha = df_cha
            st.session_state.df_all = df_all
        except FileNotFoundError:
            st.error("CSVファイルが見つかりません。『pokelist_cha.csv』と『pokelist_all.csv』が同じディレクトリにあるか確認してください。")
            return

    if 'page' not in st.session_state:
        st.session_state.page = 'title'

    if st.session_state.page == 'title':
        show_title()
    elif st.session_state.page == 'mode_select':
        show_mode_select()
    elif st.session_state.page == 'quiz':
        show_quiz()
    elif st.session_state.page == 'result':
        show_result()

if __name__ == "__main__":
    main()