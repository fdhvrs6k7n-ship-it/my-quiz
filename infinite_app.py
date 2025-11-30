import streamlit as st
import random
import pandas as pd

st.set_page_config(page_title="♾️ 無限演算法題庫", page_icon="♾️", layout="centered")

# ==========================================
# 1. 核心邏輯：演算法自動生成題目
# ==========================================

def generate_python_question():
    """隨機生成 Python 基礎題目"""
    q_type = random.choice(["list_slice", "math_op", "list_index", "string_len"])
    
    if q_type == "list_slice":
        # 生成列表切片題
        lst = [random.randint(1, 9) for _ in range(6)]
        start = random.randint(0, 2)
        end = random.randint(3, 6)
        code = f"x = {lst}\nprint(x[{start}:{end}])"
        ans = str(lst[start:end])
        expl = f"列表切片語法為 [start:end]，取出索引 {start} 到 {end-1} 的元素。"
        
    elif q_type == "math_op":
        # 生成數學運算題
        a = random.randint(10, 50)
        b = random.randint(2, 5)
        op = random.choice(["//", "%", "*"])
        code = f"print({a} {op} {b})"
        if op == "//": ans = str(a // b)
        elif op == "%": ans = str(a % b)
        else: ans = str(a * b)
        expl = f"// 為整除，% 為取餘數，* 為乘法。"

    elif q_type == "list_index":
        # 生成負索引題
        lst = [random.randint(10, 99) for _ in range(4)]
        idx = -1 * random.randint(1, 3)
        code = f"data = {lst}\nprint(data[{idx}])"
        ans = str(lst[idx])
        expl = "負索引代表從後面數過來，-1 是最後一個。"
        
    else:
        # 字串長度題
        words = ["Python", "Streamlit", "Data", "Analysis", "Coding"]
        target = random.choice(words)
        code = f"s = '{target}'\nprint(len(s))"
        ans = str(len(target))
        expl = f"len() 函數計算字串長度，'{target}' 有 {len(target)} 個字元。"

    # 生成干擾選項
    options = set()
    options.add(ans)
    while len(options) < 4:
        # 隨機生成一些假答案
        if ans.isdigit():
            fake = str(int(ans) + random.randint(-5, 5))
            if fake != ans: options.add(fake)
        else:
            options.add("Error")
            options.add("None")
            options.add("[]")
            
    return {
        "question": f"請問以下程式碼輸出為何？\n\n```python\n{code}\n```",
        "options": list(options),
        "answer": ans,
        "explanation": expl
    }

def generate_sql_question():
    """隨機生成 SQL 基礎題目"""
    tables = ["users", "orders", "products", "employees"]
    columns = ["id", "name", "price", "created_at", "email"]
    conditions = ["id > 100", "price < 50", "name LIKE 'A%'", "status = 'active'"]
    
    q_type = random.choice(["select_basic", "count", "where"])
    
    if q_type == "select_basic":
        tbl = random.choice(tables)
        q_str = f"想要從 **{tbl}** 表中選取**所有欄位**，該怎麼寫？"
        ans = f"SELECT * FROM {tbl}"
        expl = "星號 (*) 代表選取所有欄位。"
        opts = [f"SELECT * FROM {tbl}", f"SELECT all FROM {tbl}", f"GET * FROM {tbl}", f"FETCH {tbl}"]
        
    elif q_type == "count":
        tbl = random.choice(tables)
        q_str = f"如何計算 **{tbl}** 資料表中的**總筆數**？"
        ans = f"SELECT COUNT(*) FROM {tbl}"
        expl = "COUNT(*) 函數用於計算總行數。"
        opts = [f"SELECT COUNT(*) FROM {tbl}", f"SELECT SUM(*) FROM {tbl}", f"COUNT {tbl}", f"TOTAL({tbl})"]
        
    else:
        tbl = random.choice(tables)
        cond = random.choice(conditions)
        q_str = f"想要篩選 **{tbl}** 表中 **{cond}** 的資料，該用哪個關鍵字？"
        ans = "WHERE"
        expl = "WHERE 子句用於設定過濾條件。"
        opts = ["WHERE", "HAVING", "FILTER", "WHEN"]

    return {
        "question": q_str,
        "options": random.sample(opts, len(opts)), # 打亂順序
        "answer": ans,
        "explanation": expl
    }

def get_next_question():
    mode = st.session_state.mode
    if mode == "Python":
        return generate_python_question()
    else:
        return generate_sql_question()

# ==========================================
# 2. 介面設定
# ==========================================

st.title("♾️ 無限演算法題庫")

# 初始化狀態
if "current_q" not in st.session_state:
    st.session_state.current_q = None
if "answered" not in st.session_state:
    st.session_state.answered = False
if "streak" not in st.session_state:
    st.session_state.streak = 0
if "mode" not in st.session_state:
    st.session_state.mode = "SQL"

# 側邊欄
with st.sidebar:
    st.header("⚙️ 設定")
    st.session_state.mode = st.radio("選擇模式", ["SQL", "Python"])
    st.metric("🔥 連續答對", st.session_state.streak)
    if st.button("換一題 (跳過)"):
        st.session_state.current_q = get_next_question()
        st.session_state.answered = False
        st.rerun()

# 主邏輯
if st.session_state.current_q is None:
    st.info("這是不需要 AI 的無限題庫，點擊開始！")
    if st.button("🚀 開始無限刷題", type="primary"):
        st.session_state.current_q = get_next_question()
        st.rerun()

else:
    q = st.session_state.current_q
    
    st.subheader(f"[{st.session_state.mode}] 題目")
    st.markdown(q['question'])
    
    st.divider()
    
    # 這裡使用 random key 讓每次選項重置
    user_choice = st.radio(
        "請選擇答案：", 
        q['options'], 
        key=str(q['question'])+str(st.session_state.streak),
        index=None
    )
    
    if st.button("送出答案", disabled=st.session_state.answered):
        if not user_choice:
            st.toast("請先選一個答案！")
        elif user_choice == q['answer']:
            st.success("✅ 答對了！")
            if not st.session_state.answered:
                st.session_state.streak += 1
            st.session_state.answered = True
        else:
            st.error(f"❌ 答錯了！正確答案是：{q['answer']}")
            st.session_state.streak = 0 # 答錯重置連勝
            st.session_state.answered = True
            
    if st.session_state.answered:
        st.info(f"💡 解析：{q['explanation']}")
        if st.button("➡️ 下一題"):
            st.session_state.current_q = get_next_question()
            st.session_state.answered = False
            st.rerun()
