import streamlit as st
import pandas as pd
import random
import os

# ページ設定
st.set_page_config(page_title="トマト画像評価（数値尺度）", layout="centered")
st.title("トマト画像評価（数値尺度：1〜100）")

IMAGE_DIR = "images"

# 1. 初回読み込み時のみ、画像の順番をランダムにシャッフルして保存
if "initialized" not in st.session_state:
    # imagesフォルダ内のjpgファイルを取得（1.jpg〜10.jpg）
    files = [f for f in os.listdir(IMAGE_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    random.shuffle(files)
    
    st.session_state.images = files          # ランダムな画像リスト
    st.session_state.current_index = 0       # 今何枚目か（0始まり）
    st.session_state.results = []            # 評価結果の保存先
    st.session_state.initialized = True

# 現在の進行状況
total = len(st.session_state.images)
idx = st.session_state.current_index

# --- まだ10枚終わっていない場合 ---
if idx < total:
    st.progress(idx / total)
    st.write(f"進捗： **{idx + 1} / {total}** 枚目")

    # 画像の表示
    img_name = st.session_state.images[idx]
    img_path = os.path.join(IMAGE_DIR, img_name)
    st.image(img_path, caption=f"画像 {idx + 1}", use_container_width=True)

    # 入力フォーム（ボタンを押した時だけ次の画像へ進む）
    with st.form(key=f"eval_form_{idx}"):
        score = st.number_input(
            "このトマトに点数を付けてください（1〜100の整数）",
            min_value=1,
            max_value=100,
            value=50,
            step=1
        )
        submitted = st.form_submit_button("決定して次の画像へ")

        if submitted:
            # 結果を記録
            st.session_state.results.append({
                "提示順": idx + 1,
                "ファイル名": img_name,
                "点数": score
            })
            # 次の画像へ進める
            st.session_state.current_index += 1
            st.rerun()

# --- 10枚すべて終わった場合 ---
else:
    st.progress(1.0)
    st.success("すべての画像の評価が完了しました！お疲れ様でした。")

    # 結果を表（DataFrame）にする
    df = pd.DataFrame(st.session_state.results)
    st.dataframe(df, use_container_width=True)

    # CSVデータを作成（Excelで文字化けしないように utf-8-sig にする）
    csv_data = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="結果をCSVでダウンロード",
        data=csv_data,
        file_name="tomato_evaluation_results.csv",
        mime="text/csv"
    )

    # やり直すボタン（同一人物で3回試験する時などに便利）
    if st.button("最初からやり直す（再シャッフル）"):
        st.session_state.clear()
        st.rerun()