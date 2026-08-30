import streamlit as st
import pandas as pd
import random

# --- 1. データの読み込み ---
@st.cache_data
def load_data():
    # CSVの読み込み（実際のファイル名に合わせてください）
    # 例: No.,ポケモン,HP,攻撃,防御,特攻,特防,素早,合計
    df = pd.read_csv("pokemon.csv")
    return df

# --- 2. 状態（セッション）の初期化 ---
def init_question(df):
    # 正解のポケモンをランダムに1匹選ぶ
    correct_idx = random.randint(0, len(df) - 1)
    correct_pokemon = df.iloc[correct_idx]
    
    # 不正解のポケモンをランダムに3匹選ぶ
    wrong_indices = random.sample(
        [i for i in range(len(df)) if i != correct_idx], 3
    )
    wrong_pokemon_names = df.iloc[wrong_indices]['ポケモン'].tolist()
    
    # 選択肢をまとめてシャッフルする
    choices = wrong_pokemon_names + [correct_pokemon['ポケモン']]
    random.shuffle(choices)
    
    # セッションステートに保存
    st.session_state.correct_pokemon = correct_pokemon
    st.session_state.choices = choices
    st.session_state.answered = False
    
    if 'q_num' not in st.session_state:
        st.session_state.q_num = 1
    if 'score' not in st.session_state:
        st.session_state.score = 0

# --- 3. メイン処理 ---
def main():
    st.title("ポケモン種族値クイズ")
    
    try:
        df = load_data()
    except FileNotFoundError:
        st.error("pokemon.csv が見つかりません。同じディレクトリに配置してください。")
        return

    # 初回起動時に問題をセット
    if 'correct_pokemon' not in st.session_state:
        init_question(df)

    p = st.session_state.correct_pokemon
    
    # 問題文
    st.subheader(f"問{st.session_state.q_num}. 次の種族値をもつポケモンはどれか。")
    st.write(f"現在のスコア: {st.session_state.score} / {st.session_state.q_num - 1}")

    # --- 種族値のバー表示 ---
    # Max255として0.0〜1.0の割合に変換してプログレスバーで表現します
    stats = [
        ("H (HP)", p['HP']),
        ("A (攻撃)", p['攻撃']),
        ("B (防御)", p['防御']),
        ("C (特攻)", p['特攻']),
        ("D (特防)", p['特防']),
        ("S (素早)", p['素早'])
    ]
    
    for label, val in stats:
        col1, col2 = st.columns([2, 8])
        with col1:
            # 右詰めで数値を表示
            st.markdown(f"<div style='text-align: right;'><b>{label} : {val}</b></div>", unsafe_allow_html=True)
        with col2:
            # 255を超えないように上限をクリップ
            bar_val = min(val / 255.0, 1.0)
            st.progress(bar_val)
            
    st.write("---")

    # --- 選択肢と回答処理 ---
    if not st.session_state.answered:
        # 回答前
        selected = st.radio("選択肢:", st.session_state.choices)
        
        # 右詰めの決定ボタンを配置するためにカラムを分割
        col1, col2, col3 = st.columns([6, 2, 2])
        with col3:
            if st.button("決定", use_container_width=True):
                st.session_state.selected = selected
                st.session_state.answered = True
                st.rerun() # 画面を更新して結果を表示
    else:
        # 回答後（結果発表）
        selected = st.session_state.selected
        correct_name = st.session_state.correct_pokemon['ポケモン']
        
        if selected == correct_name:
            st.success(f"正解！ {correct_name} です！")
            # 重複加算を防ぐためのフラグ管理（シンプルに1回だけ加算する設計）
            if 'score_added' not in st.session_state or not st.session_state.score_added:
                st.session_state.score += 1
                st.session_state.score_added = True
        else:
            st.error(f"残念！正解は {correct_name} でした。")
            st.session_state.score_added = True
            
        # 次の問題へ進むボタン（右詰め）
        col1, col2, col3 = st.columns([6, 2, 2])
        with col3:
            if st.button("次の問題へ", use_container_width=True):
                st.session_state.q_num += 1
                st.session_state.score_added = False
                init_question(df)
                st.rerun()

if __name__ == "__main__":
    main()