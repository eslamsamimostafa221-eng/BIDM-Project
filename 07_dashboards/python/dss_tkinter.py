import tkinter as tk
from tkinter import messagebox, ttk
import numpy as np


class DSSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Decision Support System (DSS) - Decision Matrix & TOPSIS")
        self.root.geometry("1000x760")

        self.default_alts = ["Bosta", "Mylerz", "Aramex Egypt", "Option 4", "Option 5"]
        self.default_crit = ["Cost (EGP)", "Speed", "Coverage %", "Criterion 4", "Criterion 5"]
        self.default_dirs = ["Lower (↓)", "Higher (↑)", "Higher (↑)", "Higher (↑)", "Higher (↑)"]
        self.default_weights = ["0.40", "0.35", "0.25", "0.20", "0.20"]
        self.sample_vals = [
            ["35", "8", "90", "50", "50"],
            ["30", "7", "75", "50", "50"],
            ["45", "6", "95", "50", "50"],
            ["40", "7", "80", "50", "50"],
            ["38", "8", "85", "50", "50"],
        ]

        self.alt_entries = []
        self.crit_name_entries = []
        self.crit_dir_vars = []
        self.crit_weight_entries = []
        self.value_entries = []

        self._build_top_section()
        self._build_criteria_section()
        self._build_matrix_section()
        self._build_results_section()

        self.rebuild_dynamic_inputs(preserve_existing=False)

    def _build_top_section(self):
        frame = ttk.LabelFrame(self.root, text="A. Problem Definition", padding=10)
        frame.pack(fill="x", padx=10, pady=6)

        ttk.Label(frame, text="Company:").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.company_var = tk.StringVar(value="FastNile Logistics")
        ttk.Entry(frame, textvariable=self.company_var, width=26).grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(frame, text="Problem:").grid(row=0, column=2, sticky="w", padx=4, pady=4)
        self.problem_var = tk.StringVar(value="Choose best shipping partner")
        ttk.Entry(frame, textvariable=self.problem_var, width=30).grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(frame, text="Alternatives (2-5):").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.n_alts_var = tk.IntVar(value=3)
        ttk.Spinbox(frame, from_=2, to=5, textvariable=self.n_alts_var, width=6).grid(row=1, column=1, sticky="w", padx=4, pady=4)

        ttk.Label(frame, text="Criteria (2-5):").grid(row=1, column=2, sticky="w", padx=4, pady=4)
        self.n_crit_var = tk.IntVar(value=3)
        ttk.Spinbox(frame, from_=2, to=5, textvariable=self.n_crit_var, width=6).grid(row=1, column=3, sticky="w", padx=4, pady=4)

        ttk.Button(frame, text="Update Structure", command=lambda: self.rebuild_dynamic_inputs(True)).grid(
            row=1, column=4, padx=10, pady=4
        )

        self.alts_names_frame = ttk.Frame(frame)
        self.alts_names_frame.grid(row=2, column=0, columnspan=5, sticky="w", pady=(6, 0))

    def _build_criteria_section(self):
        self.crit_frame = ttk.LabelFrame(self.root, text="B1. Criteria (Name, Direction, Weight)", padding=10)
        self.crit_frame.pack(fill="x", padx=10, pady=6)

    def _build_matrix_section(self):
        self.matrix_frame = ttk.LabelFrame(self.root, text="B2. Alternatives Values", padding=10)
        self.matrix_frame.pack(fill="x", padx=10, pady=6)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=10, pady=4)
        ttk.Button(btn_frame, text="Calculate", command=self.calculate).pack(side="left")

    def _build_results_section(self):
        res_frame = ttk.LabelFrame(self.root, text="C & D. Results & Recommendation", padding=10)
        res_frame.pack(fill="both", expand=True, padx=10, pady=6)

        self.rec_label = ttk.Label(res_frame, text="Recommendation: -", font=("Segoe UI", 10, "bold"))
        self.rec_label.pack(anchor="w", pady=(0, 6))

        self.output_text = tk.Text(res_frame, height=12, font=("Consolas", 10))
        self.output_text.pack(fill="both", expand=True)

    def rebuild_dynamic_inputs(self, preserve_existing=True):
        # Snapshot current values before refreshing widgets
        old_alts = [v.get() for v in self.alt_entries] if preserve_existing else []
        old_crit_names = [v.get() for v in self.crit_name_entries] if preserve_existing else []
        old_crit_dirs = [v.get() for v in self.crit_dir_vars] if preserve_existing else []
        old_crit_weights = [v.get() for v in self.crit_weight_entries] if preserve_existing else []
        old_vals = [[cell.get() for cell in row] for row in self.value_entries] if preserve_existing else []

        n_alts = max(2, min(5, int(self.n_alts_var.get())))
        n_crit = max(2, min(5, int(self.n_crit_var.get())))
        self.n_alts_var.set(n_alts)
        self.n_crit_var.set(n_crit)

        for w in self.alts_names_frame.winfo_children():
            w.destroy()
        for w in self.crit_frame.winfo_children():
            w.destroy()
        for w in self.matrix_frame.winfo_children():
            w.destroy()

        current_alts = []
        self.alt_entries = []
        ttk.Label(self.alts_names_frame, text="Alternatives:").pack(side="left", padx=(0, 6))
        for i in range(n_alts):
            alt_val = old_alts[i] if i < len(old_alts) else self.default_alts[i]
            current_alts.append(alt_val)
            var = tk.StringVar(value=alt_val)
            ent = ttk.Entry(self.alts_names_frame, textvariable=var, width=16)
            ent.pack(side="left", padx=3)
            self.alt_entries.append(var)

        current_crit_names = []
        self.crit_name_entries = []
        self.crit_dir_vars = []
        self.crit_weight_entries = []

        for j in range(n_crit):
            c_name = old_crit_names[j] if j < len(old_crit_names) else self.default_crit[j]
            c_dir = old_crit_dirs[j] if j < len(old_crit_dirs) else self.default_dirs[j]
            c_w = old_crit_weights[j] if j < len(old_crit_weights) else self.default_weights[j]
            current_crit_names.append(c_name)

            ttk.Label(self.crit_frame, text=f"C{j+1}:").grid(row=j, column=0, padx=4, pady=2, sticky="w")
            n_var = tk.StringVar(value=c_name)
            ttk.Entry(self.crit_frame, textvariable=n_var, width=18).grid(row=j, column=1, padx=4, pady=2)

            d_var = tk.StringVar(value=c_dir)
            ttk.Combobox(
                self.crit_frame,
                textvariable=d_var,
                values=["Lower (↓)", "Higher (↑)"],
                state="readonly",
                width=12,
            ).grid(row=j, column=2, padx=4, pady=2)

            ttk.Label(self.crit_frame, text="Weight:").grid(row=j, column=3, padx=4, pady=2)
            w_var = tk.StringVar(value=c_w)
            ttk.Entry(self.crit_frame, textvariable=w_var, width=8).grid(row=j, column=4, padx=4, pady=2)

            self.crit_name_entries.append(n_var)
            self.crit_dir_vars.append(d_var)
            self.crit_weight_entries.append(w_var)

        for j in range(n_crit):
            ttk.Label(self.matrix_frame, text=current_crit_names[j], font=("Segoe UI", 9, "bold")).grid(
                row=0, column=j + 1, padx=6, pady=2
            )

        self.value_entries = []
        for i in range(n_alts):
            ttk.Label(self.matrix_frame, text=current_alts[i], font=("Segoe UI", 9, "bold")).grid(
                row=i + 1, column=0, padx=6, pady=2, sticky="w"
            )
            row_vars = []
            for j in range(n_crit):
                if i < len(old_vals) and j < len(old_vals[i]):
                    cell_val = old_vals[i][j]
                else:
                    cell_val = self.sample_vals[i][j]
                v_var = tk.StringVar(value=cell_val)
                ttk.Entry(self.matrix_frame, textvariable=v_var, width=12).grid(row=i + 1, column=j + 1, padx=4, pady=2)
                row_vars.append(v_var)
            self.value_entries.append(row_vars)

    def calculate(self):
        try:
            alts = [v.get().strip() or f"Alt {i+1}" for i, v in enumerate(self.alt_entries)]
            crit_names = [v.get().strip() or f"Crit {j+1}" for j, v in enumerate(self.crit_name_entries)]
            is_benefit = [v.get().startswith("Higher") for v in self.crit_dir_vars]
            weights = np.array([float(v.get()) for v in self.crit_weight_entries], dtype=float)

            if np.any(weights < 0) or np.sum(weights) <= 0:
                messagebox.showerror("Input Error", "Weights must be non-negative and their sum must be > 0.")
                return
            weights = weights / np.sum(weights)

            X = np.array(
                [[float(cell.get()) for cell in row] for row in self.value_entries],
                dtype=float,
            )
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numbers for weights and values.")
            return

        eps = 1e-9
        n_alts, n_crit = X.shape

        # 1. Decision Matrix (0-10)
        dm_cols = []
        for j in range(n_crit):
            col = X[:, j]
            if is_benefit[j]:
                max_v = np.max(col)
                dm_cols.append(col / (max_v if abs(max_v) > eps else eps))
            else:
                min_v = np.min(col)
                safe_col = np.where(np.abs(col) <= eps, eps, col)
                dm_cols.append(min_v / safe_col)
        dm_scores = (np.column_stack(dm_cols) @ weights) * 10.0

        # 2. TOPSIS (0-1)
        denom = np.sqrt(np.sum(X ** 2, axis=0))
        denom = np.where(denom <= eps, eps, denom)
        w_mat = (X / denom) * weights

        ideal_best = np.array([
            np.max(w_mat[:, j]) if is_benefit[j] else np.min(w_mat[:, j])
            for j in range(n_crit)
        ])
        ideal_worst = np.array([
            np.min(w_mat[:, j]) if is_benefit[j] else np.max(w_mat[:, j])
            for j in range(n_crit)
        ])

        d_best = np.sqrt(np.sum((w_mat - ideal_best) ** 2, axis=1))
        d_worst = np.sqrt(np.sum((w_mat - ideal_worst) ** 2, axis=1))
        total_d = d_best + d_worst
        topsis_scores = np.where(total_d <= eps, 0.0, d_worst / total_d)

        dm_order = np.argsort(-dm_scores)
        topsis_order = np.argsort(-topsis_scores)

        dm_ranks = np.empty(n_alts, dtype=int)
        topsis_ranks = np.empty(n_alts, dtype=int)
        for idx, alt_i in enumerate(dm_order, start=1):
            dm_ranks[alt_i] = idx
        for idx, alt_i in enumerate(topsis_order, start=1):
            topsis_ranks[alt_i] = idx

        best_dm = alts[dm_order[0]]
        best_topsis = alts[topsis_order[0]]

        if best_dm == best_topsis:
            self.rec_label.config(text=f"Recommendation ({self.company_var.get()}): Both methods select '{best_dm}'")
        else:
            self.rec_label.config(
                text=f"Recommendation ({self.company_var.get()}): DM -> '{best_dm}' | TOPSIS -> '{best_topsis}'"
            )

        lines = [
            f"Company: {self.company_var.get()} | Problem: {self.problem_var.get()}",
            "Normalized Weights: " + ", ".join(f"{crit_names[j]}={weights[j]:.3f}" for j in range(n_crit)),
            "-" * 72,
            f"{'Alternative':<18} {'DM Score':>10} {'DM Rank':>8} {'TOPSIS':>10} {'TOPSIS Rank':>12}",
            "-" * 72,
        ]
        for i in range(n_alts):
            lines.append(
                f"{alts[i]:<18} {dm_scores[i]:>10.3f} {'#' + str(dm_ranks[i]):>8} {topsis_scores[i]:>10.3f} {'#' + str(topsis_ranks[i]):>12}"
            )

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, "\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    app = DSSApp(root)
    root.mainloop()