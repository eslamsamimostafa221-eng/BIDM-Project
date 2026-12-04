# python -m streamlit run app.py
import numpy as np
import streamlit as st

st.set_page_config(page_title="Flexible DSS Dashboard", layout="wide")

st.title("Decision Support System (DSS) Dashboard")
st.write("Flexible comparison using **Decision Matrix** and **TOPSIS** with custom criteria.")


# A. Problem Definition (Alternatives & Criteria)

st.header("A. Problem Definition")

p1, p2, p3, p4 = st.columns(4)
with p1:
    company = st.text_input("Company / Organization", value="FastNile Logistics")
with p2:
    problem = st.text_input("Business Problem", value="Select the best shipping company")
with p3:
    n_alts = st.number_input("Number of Alternatives", min_value=2, max_value=6, value=3, step=1)
with p4:
    n_crit = st.number_input("Number of Criteria", min_value=2, max_value=6, value=3, step=1)

st.subheader("Alternatives Names")
alt_cols = st.columns(n_alts)
default_alts = ["Bosta", "Mylerz", "Aramex Egypt", "FedEx", "DHL", "Option 6"]
alternatives = []
for i in range(n_alts):
    with alt_cols[i]:
        alternatives.append(st.text_input(f"Alternative {i + 1}", value=default_alts[i], key=f"alt_name_{i}"))

st.subheader("Criteria Setup (Name, Direction, Weight)")
default_crit_names = ["Cost (EGP)", "Speed", "Coverage %", "Risk", "Profit", "Rating"]
default_crit_types = [
    "Lower is better (↓)",
    "Higher is better (↑)",
    "Higher is better (↑)",
    "Lower is better (↓)",
    "Higher is better (↑)",
    "Higher is better (↑)",
]
default_crit_weights = [0.40, 0.35, 0.25, 0.20, 0.20, 0.20]

crit_names = []
crit_is_benefit = []  # True = Higher is better (↑), False = Lower is better (↓)
raw_weights = []

for j in range(n_crit):
    cc1, cc2, cc3 = st.columns([2, 1.5, 1])
    with cc1:
        cname = st.text_input(
            f"Criterion {j + 1} Name",
            value=default_crit_names[j],
            key=f"crit_name_{j}",
        )
    with cc2:
        ctype = st.selectbox(
            f"Direction ({cname})",
            options=["Lower is better (↓)", "Higher is better (↑)"],
            index=0 if default_crit_types[j].startswith("Lower") else 1,
            key=f"crit_type_{j}",
        )
    with cc3:
        cweight = st.number_input(
            f"Weight ({cname})",
            min_value=0.0,
            max_value=1.0,
            value=float(default_crit_weights[j]),
            step=0.05,
            key=f"crit_weight_{j}",
        )

    crit_names.append(cname)
    crit_is_benefit.append(ctype.startswith("Higher"))
    raw_weights.append(cweight)

weights = np.array(raw_weights, dtype=float)
if weights.sum() == 0:
    st.error("Please enter at least one criterion weight greater than 0.")
    st.stop()
weights = weights / weights.sum()


# B. Data Input Matrix

st.header("B. Enter Values for Each Alternative")

# Sample values matching the image for the first 3 alternatives & 3 criteria
sample_matrix = [
    [35.0, 8.0, 90.0],
    [30.0, 7.0, 75.0],
    [45.0, 6.0, 95.0],
]

data_rows = []
for i in range(n_alts):
    st.markdown(f"**{alternatives[i]}**")
    val_cols = st.columns(n_crit)
    row_vals = []
    for j in range(n_crit):
        default_val = 50.0
        if i < len(sample_matrix) and j < len(sample_matrix[i]):
            default_val = sample_matrix[i][j]

        arrow = "↑" if crit_is_benefit[j] else "↓"
        with val_cols[j]:
            v = st.number_input(
                f"{crit_names[j]} {arrow}",
                value=float(default_val),
                step=1.0,
                key=f"val_{i}_{j}",
            )
            row_vals.append(v)
    data_rows.append(row_vals)


# C & D. Calculate, Results & Recommendation

st.header("C & D. Results & Recommendation")

if st.button("Calculate", type="primary"):
    X = np.array(data_rows, dtype=float)
    eps = 1e-9

    # 1. Decision Matrix (0-10 scale)
    dm_norm_cols = []
    for j in range(n_crit):
        col = X[:, j]
        if crit_is_benefit[j]:
            # Higher is better (↑): value / max
            max_v = np.max(col)
            norm_col = col / (max_v if abs(max_v) > eps else eps)
        else:
            # Lower is better (↓): min / value
            min_v = np.min(col)
            safe_col = np.where(np.abs(col) <= eps, eps, col)
            norm_col = min_v / safe_col
        dm_norm_cols.append(norm_col)

    dm_norm = np.column_stack(dm_norm_cols)
    dm_scores = (dm_norm @ weights) * 10.0

    # 2. TOPSIS (0-1 scale)
    denom = np.sqrt(np.sum(X ** 2, axis=0))
    denom = np.where(denom <= eps, eps, denom)
    topsis_weighted = (X / denom) * weights

    ideal_best = np.zeros(n_crit, dtype=float)
    ideal_worst = np.zeros(n_crit, dtype=float)
    for j in range(n_crit):
        if crit_is_benefit[j]:
            ideal_best[j] = np.max(topsis_weighted[:, j])
            ideal_worst[j] = np.min(topsis_weighted[:, j])
        else:
            ideal_best[j] = np.min(topsis_weighted[:, j])
            ideal_worst[j] = np.max(topsis_weighted[:, j])

    dist_best = np.sqrt(np.sum((topsis_weighted - ideal_best) ** 2, axis=1))
    dist_worst = np.sqrt(np.sum((topsis_weighted - ideal_worst) ** 2, axis=1))
    total_dist = dist_best + dist_worst
    topsis_scores = np.where(total_dist <= eps, 0.0, dist_worst / total_dist)

    # Ranks (1 = best)
    dm_order = np.argsort(-dm_scores)
    topsis_order = np.argsort(-topsis_scores)

    dm_ranks = np.empty(n_alts, dtype=int)
    topsis_ranks = np.empty(n_alts, dtype=int)
    for rank_pos, alt_idx in enumerate(dm_order, start=1):
        dm_ranks[alt_idx] = rank_pos
    for rank_pos, alt_idx in enumerate(topsis_order, start=1):
        topsis_ranks[alt_idx] = rank_pos

    best_dm = alternatives[dm_order[0]]
    best_topsis = alternatives[topsis_order[0]]

    # Recommendation
    st.subheader(f"Recommendation — {company}")
    st.write(f"**Problem:** {problem}")
    if best_dm == best_topsis:
        st.success(f"Both Decision Matrix and TOPSIS recommend **{best_dm}**.")
    else:
        st.info(
            f"Decision Matrix recommends **{best_dm}**, while TOPSIS recommends **{best_topsis}**."
        )

    # Normalized weights summary
    st.caption(
        "Normalized Weights: "
        + ", ".join([f"{crit_names[j]} = {weights[j]:.2f}" for j in range(n_crit)])
    )

    # Results Table
    st.subheader("Ranking Results")
    h1, h2, h3, h4, h5 = st.columns([2, 1.5, 1, 1.5, 1])
    h1.markdown("**Alternative**")
    h2.markdown("**DM Score (0-10)**")
    h3.markdown("**DM Rank**")
    h4.markdown("**TOPSIS (0-1)**")
    h5.markdown("**TOPSIS Rank**")
    st.divider()

    for i in range(n_alts):
        c_a, c_b, c_c, c_d, c_e = st.columns([2, 1.5, 1, 1.5, 1])
        c_a.write(alternatives[i])
        c_b.write(f"{dm_scores[i]:.3f}")
        c_c.write(f"#{dm_ranks[i]}")
        c_d.write(f"{topsis_scores[i]:.3f}")
        c_e.write(f"#{topsis_ranks[i]}")

    # Visual Comparison
    st.subheader("Visual Comparison")
    ch1, ch2 = st.columns(2)
    with ch1:
        st.markdown("**Decision Matrix Scores (0-10)**")
        for i in dm_order:
            pct = float(np.clip(dm_scores[i] / 10.0, 0.0, 1.0))
            st.write(f"**{alternatives[i]}**: {dm_scores[i]:.3f} / 10")
            st.progress(pct)

    with ch2:
        st.markdown("**TOPSIS Scores (0-1)**")
        for i in topsis_order:
            pct = float(np.clip(topsis_scores[i], 0.0, 1.0))
            st.write(f"**{alternatives[i]}**: {topsis_scores[i]:.3f} / 1.0")
            st.progress(pct)