# Tsiveriotis-Fernandes Convertible Bond Tree Pricer (`convertible-bond-tree-pricer`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** convertible bond pricer implementing the **Tsiveriotis-Fernandes (1998)** binomial tree splitting equity value (discounted at $r$) from cash-only credit value (discounted at $r + s$), with issuer call, investor put, bond floor, parity, equity delta, and CS01.  
> 零依赖纯 Python **可转债二叉树定价引擎（Tsiveriotis-Fernandes 模型）**：分离转股期权与纯债信用折现，精确处理赎回/回售条款，输出纯债底、转股平价、Delta 与信用利差敏感度 CS01。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/convertible-bond-tree-pricer.git
cd convertible-bond-tree-pricer
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m conv_bond --report docs/sample_cb_report.html
open docs/sample_cb_report.html
```

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
