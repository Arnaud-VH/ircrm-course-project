#Save the result tables as CSV (full precision) and LaTeX (for the report).
#The LaTeX is written by hand to avoid an extra package and to control the layout.
import numpy as np

from settings import TABLE_DIR


def format_number(value, decimals):
    if isinstance(value, (bool, np.bool_)):
        return "yes" if value else "no"
    return f"{value:.{decimals}f}"


def write_latex_table(table, headers, decimals, path):
    #headers and decimals have one entry per column of the table
    lines = []
    lines.append("\\begin{tabular}{l" + "r" * len(headers) + "}")
    lines.append("\\toprule")
    lines.append("Date & " + " & ".join(headers) + " \\\\")
    lines.append("\\midrule")
    for date, row in table.iterrows():
        cells = [format_number(value, d) for value, d in zip(row.values, decimals)]
        lines.append(date + " & " + " & ".join(cells) + " \\\\")
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    path.write_text("\n".join(lines) + "\n")


def save_parameter_table(results, name):
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(TABLE_DIR / f"{name}.csv")

    columns = ["ns_b0", "ns_b1", "ns_b2", "ns_tau1", "ns_rmse_bp",
               "sv_b0", "sv_b1", "sv_b2", "sv_b3", "sv_tau1", "sv_tau2", "sv_rmse_bp"]
    headers = ["$\\beta_0$", "$\\beta_1$", "$\\beta_2$", "$\\tau_1$", "RMSE",
               "$\\beta_0$", "$\\beta_1$", "$\\beta_2$", "$\\beta_3$", "$\\tau_1$", "$\\tau_2$", "RMSE"]
    decimals = [2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1]
    write_latex_table(results[columns], headers, decimals, TABLE_DIR / f"{name}.tex")


def save_test_table(test_table):
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    test_table.to_csv(TABLE_DIR / "tests.csv")

    #lambda, then whether each test rejects NS
    columns = ["lambda", "lr_reject_q1", "lr_reject_q2", "f_reject_q1", "f_reject_q2"]
    headers = ["$\\lambda$", "LR $q=1$", "LR $q=2$", "F $q=1$", "F $q=2$"]
    decimals = [1, 0, 0, 0, 0]
    write_latex_table(test_table[columns], headers, decimals, TABLE_DIR / "tests.tex")


def save_comparison_table(comparison):
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(TABLE_DIR / "comparison_no20.csv")

    #First three columns use all maturities, last three leave out the 20Y
    headers = ["RSS NS", "RSS Sv", "$\\lambda$", "RSS NS", "RSS Sv", "$\\lambda$"]
    decimals = [4, 4, 1, 4, 4, 1]
    write_latex_table(comparison, headers, decimals, TABLE_DIR / "comparison_no20.tex")
